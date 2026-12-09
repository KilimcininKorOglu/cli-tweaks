"""git-protect blocks a write to the global ignore file and lets a read pass.

Usage: python3 -I read_probe.py <hook>
The hook is git-protect.py or the compiled git-protect binary.

Expected values come from the rule "block only when the ignore file is a
written target" and from which file each shell command writes.
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fixture import Fixture, bashPayload  # noqa: E402

NAME = "~/.gitignore" + "_global"
SOURCE = "/tmp/d/.gitignore" + "_global"
# A cwd of HOME means the fixture home directory.
HOME = "HOME"
CASES = [
    # (want block, cwd, command)
    (False, "/tmp", f"cp {NAME} /tmp/x"),
    (False, "/tmp", f"cp {NAME} /tmp/x > /dev/null"),
    (False, "/tmp", f"cat {NAME} > /tmp/x"),
    (False, "/tmp", f"sed -n 37p {NAME}"),
    (False, "/tmp", f"sed -n p {NAME} >> /tmp/x"),
    (False, "/tmp", f"ln -s {NAME} /tmp/link"),
    (False, "/tmp", f"install -m 644 {NAME} /tmp/x"),
    (False, "/tmp", f"cp {SOURCE} /tmp/"),
    (True, "/tmp", f"cp /tmp/x {NAME}"),
    (True, "/tmp", "cp /tmp/x $HOME/.gitignore" + "_global"),
    (True, "/tmp", f"cp {SOURCE} ~"),
    (True, "/tmp", f"cp {SOURCE} ~/"),
    (True, "/tmp", f"cp {SOURCE} $HOME"),
    (True, HOME, f"cp {SOURCE} ."),
    (True, "/tmp", f"cp -t ~ {SOURCE}"),
    (True, "/tmp", f"cp --target-directory=~ {SOURCE}"),
    (True, "/tmp", f"install /tmp/x {NAME}"),
    (True, "/tmp", f"ln -sf /tmp/x {NAME}"),
    (True, HOME, f"ln -s {SOURCE}"),
    (True, "/tmp", f"echo x >> {NAME}"),
    (True, "/tmp", f"echo x > {NAME}"),
    (True, "/tmp", f"echo x &>> {NAME}"),
    (True, "/tmp", f"echo x &> {NAME}"),
    (True, "/tmp", f"cat /tmp/x > {NAME}"),
    (True, "/tmp", f"sed -i '' s/a/b/ {NAME}"),
    (True, "/tmp", f"sed -i.bak s/a/b/ {NAME}"),
    (True, "/tmp", f"sed -ni p {NAME}"),
    (True, "/tmp", f"sed --in-place s/a/b/ {NAME}"),
    (True, "/tmp", f"rm {NAME}"),
    (True, "/tmp", f"mv {NAME} /tmp/x"),
    (True, "/tmp", f"mv /tmp/x {NAME}"),
    (True, "/tmp", f"echo x | tee -a {NAME}"),
    (True, "/tmp", f"truncate -s 0 {NAME}"),
    (True, "/tmp", f"dd if=/tmp/x of={NAME}"),
    (True, "/tmp", "echo '!CLAUDE.md' &>> .gitignore"),
    (True, "/tmp", "echo '!CLAUDE.md' >> .gitignore"),
    (False, "/tmp", "echo '!notes.txt' &>> .gitignore"),
    (True, "/tmp", f"cp /tmp/x {NAME} 2>/dev/null"),
    (True, "/tmp", f"cp /tmp/x {NAME} 2>&1"),
    (True, "/tmp", f"cp /tmp/x {NAME} < /dev/null"),
    (True, "/tmp", f"cp /tmp/x {NAME} >| /tmp/log"),
    (True, "/tmp", f"ln -sf /tmp/x {NAME} 2>/dev/null"),
    (True, "/tmp", f"install /tmp/x {NAME} 2>&1"),
    (True, "/tmp", f"sed -I '' s/a/b/ {NAME}"),
    (True, "/tmp", f"sed -n 'w {NAME}' /tmp/x"),
    (True, "/tmp", f"sed -e 's/a/b/w {NAME}' /tmp/x"),
    (True, "/tmp", f"sed -nI.bak p {NAME}"),
    (False, "/tmp", "sed -n 37p $HOME/.gitignore" + "_global"),
    (False, HOME, "sed -n 37p .gitignore" + "_global"),
    (False, "/tmp", f"cp {NAME} /tmp/x 2>/dev/null"),
    (False, "/tmp", f"cp {NAME} /tmp/x 2>&1"),
]


def runCases(hook: str, fixture: Fixture) -> int:
    """Run every case and return the number of failures."""
    failures = 0
    for wantBlock, cwd, command in CASES:
        where = str(fixture.home) if cwd == HOME else cwd
        code, _, _ = fixture.runChecked(hook, bashPayload(command, where))
        if code not in (0, 2):
            raise RuntimeError(f"hook exited {code} on {command!r}")
        if (code == 2) != wantBlock:
            failures += 1
            print(f"FAIL want {'block' if wantBlock else 'pass'}: {command} (cwd {cwd})")
    return failures


def main() -> int:
    hook = sys.argv[1]
    with tempfile.TemporaryDirectory() as base:
        failures = runCases(hook, Fixture(Path(base)))
    print(f"read_probe {hook}: cases={len(CASES)} failures={failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
