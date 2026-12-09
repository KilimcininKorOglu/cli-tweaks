"""git-protect anchors slash patterns to the repository root, as git does.

Usage: python3 -I test_anchor.py <hook>
The hook is git-protect.py or the compiled git-protect binary.

Expected values follow gitignore(5): a pattern with a slash at the start or in
the middle is relative to the repository root; a pattern without one matches at
any level; a leading "**/" matches in all directories, the root included.
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fixture import Fixture, bashPayload  # noqa: E402

TRACKED = ["DESIGN.md", "sub/DESIGN.md", "README.md", "sub/x.txt"]
ADD = "git " + "add -- "


def setup(fixture: Fixture, base: Path) -> Path:
    repo = fixture.newRepo(base, "repo", True)
    for rel in TRACKED:
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x\n", encoding="utf-8")
    fixture.git(repo, "add", "-f", "--", *TRACKED)
    fixture.git(repo, "commit", "-qm", "init")
    return repo


def cases(repo: Path) -> list:
    sub = repo / "sub"
    return [
        ("root DESIGN.md is anchored and protected", repo, ADD + "DESIGN.md", True),
        ("nested DESIGN.md is outside /DESIGN.md", repo, ADD + "sub/DESIGN.md", False),
        ("../DESIGN.md from sub resolves to the root file", sub, ADD + "../DESIGN.md", True),
        ("DESIGN.md from sub is sub/DESIGN.md", sub, ADD + "DESIGN.md", False),
        ("file under root build/ is protected", repo, ADD + "build/app.js", True),
        ("file under sub/build/ is not", repo, ADD + "sub/build/app.js", False),
        ("memory/sessions/* covers a file there", repo, ADD + "memory/sessions/a.json", True),
        ("memory/sessions/* covers a nested file", repo, ADD + "memory/sessions/d/a.json", True),
        ("memory/sessions/* is anchored to the root", repo, ADD + "x/memory/sessions/a.json", False),
        ("**/ matches at the root", repo, ADD + "settings.local.json", True),
        ("**/ matches in a subdirectory", repo, ADD + "sub/settings.local.json", True),
        ("floating .claude/ matches at any level", repo, ADD + "sub/.claude/settings.json", True),
        ("floating *.log matches at any level", sub, ADD + "x.log", True),
        ("plain file passes", repo, ADD + "README.md", False),
        ("git -C sub resolves against sub", repo, "git -C sub " + "add -- ../DESIGN.md", True),
    ]


def blocked(fixture: Fixture, hook: str, repo: Path, cwd: Path, command: str) -> bool:
    code, _, _ = fixture.runChecked(hook, bashPayload(command, cwd), repo)
    if code not in (0, 2):
        raise RuntimeError(f"hook exited {code} on {command!r}")
    return code == 2


def runCases(fixture: Fixture, hook: str, repo: Path) -> int:
    failures = 0
    for name, cwd, command, expected in cases(repo):
        actual = blocked(fixture, hook, repo, cwd, command)
        if actual != expected:
            failures += 1
            print(f"FAIL {name}: expected blocked={expected}, got {actual}")
    with open(repo / "DESIGN.md", "a", encoding="utf-8") as handle:
        handle.write("y\n")
    if not blocked(fixture, hook, repo, repo / "sub", "git " + "commit -a -m x"):
        failures += 1
        print("FAIL commit -a from sub with root DESIGN.md changed: expected blocked=True, got False")
    return failures


def main() -> int:
    hook = sys.argv[1]
    with tempfile.TemporaryDirectory() as base:
        fixture = Fixture(Path(base))
        failures = runCases(fixture, hook, setup(fixture, Path(base)))
    print(f"test_anchor {hook}: cases={len(cases(Path('.'))) + 1} failures={failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
