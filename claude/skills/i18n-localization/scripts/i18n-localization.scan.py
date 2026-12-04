#!/usr/bin/env python3
"""Scan a project for internationalization problems.

Two checks run in one pass:

1. Locale parity: every language compared with a base language for missing
   keys, extra keys, missing namespace files, mismatched placeholders and
   empty values.
2. Hardcoded UI text: candidate strings in .tsx, .jsx, .vue, .svelte and
   .html files that are not routed through a translation function.

The text check is a heuristic. Every candidate needs a human or model review.

Usage: i18n-localization.scan.py <project_path> [--base LANG] [--max-text N]

Exit code: 0 no findings, 1 findings, 2 usage error or unreadable file.
"""
import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

SKIP_DIRS = {
    "node_modules", ".git", "dist", "build", "out", "coverage", ".next",
    ".nuxt", ".svelte-kit", "__pycache__", ".venv", "venv", "vendor", "target",
}
LOCALE_DIR_NAMES = {"locales", "locale", "translations", "lang", "i18n", "messages"}
UI_SUFFIXES = {".tsx", ".jsx", ".vue", ".svelte", ".html"}
TEST_MARKERS = (".test.", ".spec.", ".stories.")

LANG_TAG = re.compile(r"^[A-Za-z]{2,3}(?:[-_][A-Za-z0-9]{2,8})*$")
PLACEHOLDER = re.compile(r"\{\{?\s*([A-Za-z_][\w.]*)")
BLOCKS = re.compile(r"<!--.*?-->|<(script|style)\b.*?</\1\s*>", re.S | re.I)
TAG_TEXT = re.compile(r"<[A-Za-z][^<>]*>([^<>]+)(?=<)")
# In TypeScript files a "<" that follows a word character opens a generic
# such as useState<string>, not a tag.
TAG_TEXT_TS = re.compile(r"(?<![\w$])<[A-Za-z][^<>]*>([^<>]+)(?=<)")
TS_SUFFIXES = {".tsx"}
STRAY_BRACE = re.compile(r"[{}]")
ATTR_TEXT = re.compile(
    r"""\b(?:title|placeholder|alt|aria-label|label)\s*=\s*["']([^"'{}]+)["']"""
)
EXPRESSION = re.compile(r"\{\{.*?\}\}|\{[^{}]*\}", re.S)
ENTITY = re.compile(r"&#?\w+;")
WORD = re.compile(r"[^\W\d_]{3,}")


@dataclass
class Finding:
    kind: str  # "error", "locale" or "text"
    where: str
    message: str


@dataclass
class Stats:
    locale_groups: int = 0
    locale_files: int = 0
    skipped_json: int = 0
    ui_files: int = 0
    languages: set = field(default_factory=set)


def iter_files(root: Path, suffixes: set) -> list:
    """Return files with the given suffixes, skipping generated directories."""
    found = []
    for current, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            if Path(name).suffix in suffixes:
                found.append(Path(current) / name)
    return found


def shown(path: Path, root: Path) -> str:
    return str(path.relative_to(root))


def load_json(path: Path, root: Path, findings: list) -> Optional[dict]:
    """Parse one locale file. A failure becomes an error finding."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        findings.append(Finding("error", shown(path, root), f"cannot read locale file: {exc}"))
        return None
    if not isinstance(data, dict):
        findings.append(Finding("error", shown(path, root), "top-level JSON value is not an object"))
        return None
    return data


def flatten(data: dict, prefix: str = "") -> dict:
    """Flatten nested objects into dotted keys."""
    flat = {}
    for key, value in data.items():
        full = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            flat.update(flatten(value, full))
        else:
            flat[full] = value
    return flat


def split_locale_path(rel: Path) -> Optional[tuple]:
    """Split a path into (locale directory parts, language, namespace).

    Supports locales/en.json and locales/en/common.json style layouts.
    """
    parts = rel.parts
    indexes = [i for i, part in enumerate(parts[:-1]) if part in LOCALE_DIR_NAMES]
    if not indexes:
        return None
    last = indexes[-1]
    tail = parts[last + 1:]
    if len(tail) == 1:
        return parts[: last + 1], Path(tail[0]).stem, ""
    namespace = "/".join(tail[1:-1] + (Path(tail[-1]).stem,))
    return parts[: last + 1], tail[0], namespace


def collect_locales(root: Path, findings: list, stats: Stats) -> dict:
    """Group locale files by locale directory, language and namespace."""
    groups: dict = {}
    for path in iter_files(root, {".json"}):
        rel = path.relative_to(root)
        if root.name in LOCALE_DIR_NAMES:
            rel = Path(root.name) / rel
        split = split_locale_path(rel)
        if split is None:
            continue
        base_dir, lang, namespace = split
        if not LANG_TAG.match(lang):
            stats.skipped_json += 1
            continue
        data = load_json(path, root, findings)
        if data is None:
            continue
        groups.setdefault(base_dir, {}).setdefault(lang, {})[namespace] = flatten(data)
        stats.locale_files += 1
        stats.languages.add(lang)
    return groups


def placeholders(value: object) -> set:
    if not isinstance(value, str):
        return set()
    return set(PLACEHOLDER.findall(value))


def is_empty(value: object) -> bool:
    return isinstance(value, str) and not value.strip()


def sample(keys: set, limit: int = 5) -> str:
    ordered = sorted(keys)
    text = ", ".join(ordered[:limit])
    extra = len(ordered) - limit
    return f"{text} (+{extra} more)" if extra > 0 else text


def locale_where(label: str, lang: str, namespace: str) -> str:
    return f"{label} [{lang}{'/' + namespace if namespace else ''}]"


def compare_namespace(where: str, base: dict, other: dict, findings: list) -> None:
    missing = base.keys() - other.keys()
    extra = other.keys() - base.keys()
    common = base.keys() & other.keys()
    if missing:
        findings.append(Finding("locale", where, f"{len(missing)} keys missing: {sample(missing)}"))
    if extra:
        findings.append(Finding("locale", where, f"{len(extra)} keys not in base: {sample(extra)}"))
    mismatched = {k for k in common if placeholders(base[k]) != placeholders(other[k])}
    if mismatched:
        findings.append(Finding("locale", where, f"placeholders differ from base in {len(mismatched)} keys: {sample(mismatched)}"))
    empty = {k for k in common if is_empty(other[k]) and not is_empty(base[k])}
    if empty:
        findings.append(Finding("locale", where, f"{len(empty)} keys are empty: {sample(empty)}"))


def compare_language(label: str, base: str, lang: str, langs: dict, findings: list) -> None:
    base_files, other_files = langs[base], langs[lang]
    for namespace in sorted(base_files):
        where = locale_where(label, lang, namespace)
        if namespace not in other_files:
            findings.append(Finding("locale", where, f"file missing ({len(base_files[namespace])} keys in base)"))
        else:
            compare_namespace(where, base_files[namespace], other_files[namespace], findings)
    for namespace in sorted(set(other_files) - set(base_files)):
        findings.append(Finding("locale", locale_where(label, lang, namespace), "file has no counterpart in base"))


def pick_base(langs: list, wanted: Optional[str]) -> Optional[str]:
    if wanted:
        return wanted if wanted in langs else None
    return "en" if "en" in langs else langs[0]


def scan_locales(root: Path, wanted: Optional[str], findings: list, stats: Stats) -> None:
    groups = collect_locales(root, findings, stats)
    for base_dir, langs in sorted(groups.items()):
        label = "/".join(base_dir)
        stats.locale_groups += 1
        base = pick_base(sorted(langs), wanted)
        if base is None:
            findings.append(Finding("locale", label, f"base language '{wanted}' not found among {sorted(langs)}"))
            continue
        for lang in sorted(langs):
            if lang != base:
                compare_language(label, base, lang, langs, findings)


def has_words(text: str) -> bool:
    """True when the text holds a word outside template expressions.

    A brace left after removing the balanced expressions means the text is a
    code fragment such as "{items.map((item) = (", not a text node.
    """
    visible = ENTITY.sub(" ", EXPRESSION.sub(" ", text))
    if STRAY_BRACE.search(visible):
        return False
    return WORD.search(visible) is not None


def blank_blocks(content: str) -> str:
    """Remove comments, script and style blocks but keep line numbers."""
    return BLOCKS.sub(lambda m: "\n" * m.group(0).count("\n"), content)


def line_of(body: str, offset: int) -> int:
    return body.count("\n", 0, offset) + 1


def text_candidates(body: str, tag_text: "re.Pattern" = TAG_TEXT) -> list:
    """Return (offset, text) pairs for text nodes and UI attributes."""
    found = []
    for pattern in (tag_text, ATTR_TEXT):
        for match in pattern.finditer(body):
            text = match.group(1)
            if has_words(text):
                lead = len(text) - len(text.lstrip())
                found.append((match.start(1) + lead, " ".join(text.split())[:60]))
    return sorted(found)


def is_test_file(rel: Path) -> bool:
    return "__tests__" in rel.parts or any(marker in rel.name for marker in TEST_MARKERS)


def scan_ui_file(path: Path, root: Path, findings: list) -> None:
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        findings.append(Finding("error", shown(path, root), f"cannot read source file: {exc}"))
        return
    # "=>" would end a tag early, so blank its ">" without moving offsets.
    body = blank_blocks(content).replace("=>", "= ")
    tag_text = TAG_TEXT_TS if path.suffix in TS_SUFFIXES else TAG_TEXT
    for offset, text in text_candidates(body, tag_text):
        findings.append(Finding("text", f"{shown(path, root)}:{line_of(body, offset)}", text))


def scan_ui(root: Path, findings: list, stats: Stats) -> None:
    for path in iter_files(root, UI_SUFFIXES):
        if is_test_file(path.relative_to(root)):
            continue
        stats.ui_files += 1
        scan_ui_file(path, root, findings)


def print_report(findings: list, stats: Stats, max_text: int) -> None:
    print(f"Checked: {stats.locale_files} locale files in {stats.locale_groups} locale "
          f"directories ({len(stats.languages)} languages), {stats.ui_files} UI source files.")
    if stats.skipped_json:
        print(f"Skipped {stats.skipped_json} JSON files in locale directories whose folder is not a language tag.")
    sections = (("error", "READ ERRORS"), ("locale", "LOCALE FILES"), ("text", "HARDCODED UI TEXT (candidates)"))
    for kind, title in sections:
        items = [f for f in findings if f.kind == kind]
        print(f"\n[{title}] {len(items)}")
        limit = max_text if kind == "text" else len(items)
        for item in items[:limit]:
            print(f"  {item.where}: {item.message}")
        if len(items) > limit:
            print(f"  ... {len(items) - limit} more not shown (raise --max-text)")


def parse_args(argv: list) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Scan a project for i18n problems.")
    parser.add_argument("path", help="project directory")
    parser.add_argument("--base", help="base language to compare against (default: en, else first)")
    parser.add_argument("--max-text", type=int, default=100, help="hardcoded text candidates to print")
    return parser.parse_args(argv)


def main(argv: list) -> int:
    args = parse_args(argv)
    root = Path(args.path).resolve()
    if not root.is_dir():
        print(f"error: {args.path} is not a directory", file=sys.stderr)
        return 2
    findings: list = []
    stats = Stats()
    scan_locales(root, args.base, findings, stats)
    scan_ui(root, findings, stats)
    print_report(findings, stats, args.max_text)
    if any(f.kind == "error" for f in findings):
        return 2
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
