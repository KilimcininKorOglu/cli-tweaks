"""Group a dependency-check JSON report by package and by the Gradle configurations that pull it in.

Usage: python3 -I classify_depcheck.py <dependency-check-report.json>

AGP projects list one package several times (the .aar plus each transformed classes.jar),
so findings are merged by package URL. Each package is placed in the most exposed class
of the configurations that resolve it: runtime > compile > test > build tooling.
"""

import json
import re
import sys
from collections import defaultdict

CLASS_ORDER = ("runtime", "compile", "test", "build-tooling")

# "test" as a word of the configuration name (testRuntimeClasspath,
# debugUnitTestRuntimeClasspath, _internal-unified-test-platform-core), never as
# part of another word such as "latest".
TEST_WORD = re.compile(r"(^test|Test|[-_]test)")


def config_class(name: str) -> str:
    """Return the exposure class of one Gradle configuration name."""
    lowered = name.lower()
    if TEST_WORD.search(name):
        return "test"
    if lowered.endswith("runtimeclasspath"):
        return "runtime"
    if lowered.endswith("compileclasspath") or lowered.endswith("dependenciesmetadata"):
        return "compile"
    return "build-tooling"


def package_id(dep: dict) -> str:
    """Return the package URL of a dependency, or its file name when it has none."""
    packages = dep.get("packages") or []
    return packages[0]["id"] if packages else dep["fileName"]


def cpe_ids(dep: dict) -> list[str]:
    """Return the CPEs dependency-check matched the dependency to."""
    return sorted({v["id"] for v in dep.get("vulnerabilityIds") or [] if v.get("id")})


def collect(report: dict) -> dict[str, dict]:
    """Merge every vulnerable dependency entry into one record per package."""
    merged: dict[str, dict] = defaultdict(lambda: {"configs": set(), "cves": {}, "cpes": set()})
    for dep in report.get("dependencies") or []:
        vulns = dep.get("vulnerabilities") or []
        if not vulns:
            continue
        rec = merged[package_id(dep)]
        rec["configs"].update(ref.split(":", 1)[-1] for ref in dep.get("projectReferences") or [])
        rec["cpes"].update(cpe_ids(dep))
        for vuln in vulns:
            rec["cves"][vuln["name"]] = vuln.get("severity", "UNKNOWN")
    return merged


def exposure(configs: set[str]) -> str:
    """Return the most exposed class among a package's configurations."""
    classes = {config_class(c) for c in configs} or {"build-tooling"}
    return next(c for c in CLASS_ORDER if c in classes)


def main(path: str) -> int:
    """Print the grouped findings; exit 0 whatever was found, 2 on a bad report."""
    with open(path, encoding="utf-8") as handle:
        report = json.load(handle)
    if "dependencies" not in report:
        print(f"not a dependency-check report: {path}", file=sys.stderr)
        return 2
    print(f"dependencies analyzed: {len(report['dependencies'])}")
    grouped: dict[str, list[tuple[str, dict]]] = defaultdict(list)
    for pkg, rec in collect(report).items():
        grouped[exposure(rec["configs"])].append((pkg, rec))
    for cls in CLASS_ORDER:
        items = sorted(grouped.get(cls, []))
        print(f"\n== {cls}: {len(items)} vulnerable packages")
        for pkg, rec in items:
            sev = sorted(set(rec["cves"].values()))
            print(f"- {pkg}  CVEs: {len(rec['cves'])} {sev}")
            print(f"  matched CPEs: {', '.join(sorted(rec['cpes'])) or 'none'}")
            print(f"  CVE ids: {', '.join(sorted(rec['cves']))}")
            print(f"  configurations: {', '.join(sorted(rec['configs']))}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: classify_depcheck.py <dependency-check-report.json>", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
