"""Shared fixture for the git-protect behavior suites.

Every suite runs the hook with a throwaway HOME whose global gitignore holds
FIXTURE_IGNORE, and every git call reads a throwaway global config that names
that file. The machine's own ignore rules, git config and git hooks never
reach a test, so a suite gives the same result on every machine.
"""
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

FIXTURE_IGNORE = "\n".join([
    ".claude/",
    "CLAUDE.md",
    "/DESIGN.md",
    "plan.md",
    "memory/sessions/*",
    "**/settings.local.json",
    "*.db",
    "*.log",
    "sast/",
    "node_modules/",
    ".cache/",
    "/build/",
    "dist/",
    ".env",
    ".env.*",
    "!.env.example",
]) + "\n"

# A PreToolUse hook that has not exited within the registration timeout does
# not block the call.
HOOK_TIMEOUT_SECONDS = 5


class Fixture:
    """A throwaway HOME with the fixture ignore file and git config."""

    def __init__(self, base: Path) -> None:
        self.home = base / "home"
        self.home.mkdir()
        self.ignore = self.home / ".gitignore_global"
        self.ignore.write_text(FIXTURE_IGNORE, encoding="utf-8")
        gitconfig = self.home / ".gitconfig"
        gitconfig.write_text(
            f"[core]\n\texcludesfile = {self.ignore}\n"
            "[user]\n\tname = test\n\temail = test@example.com\n"
            "[init]\n\tdefaultBranch = main\n",
            encoding="utf-8",
        )
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(HOME=str(self.home), GIT_CONFIG_GLOBAL=str(gitconfig), GIT_CONFIG_NOSYSTEM="1")
        self.env = env

    def git(self, repo: Path, *args: str) -> str:
        """Run git in repo and return stdout; a failed call stops the suite."""
        result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=self.env)
        if result.returncode != 0:
            raise RuntimeError(f"git {' '.join(args)} failed in {repo}: {result.stderr.strip()}")
        return result.stdout

    def gitIgnores(self, repo: Path, rel: str) -> bool:
        """Return git's own answer to whether rel is ignored in repo."""
        result = subprocess.run(
            ["git", "check-ignore", "-q", "--no-index", "--", rel],
            cwd=repo, capture_output=True, text=True, env=self.env,
        )
        if result.returncode not in (0, 1):
            raise RuntimeError(f"git check-ignore {rel} failed in {repo}: {result.stderr.strip()}")
        return result.returncode == 0

    def newRepo(self, base: Path, name: str, ignoreCase: bool) -> Path:
        """Create an empty repository with an explicit core.ignorecase value."""
        repo = base / name
        repo.mkdir(parents=True)
        self.git(repo, "init", "-q")
        self.git(repo, "config", "core.ignorecase", "true" if ignoreCase else "false")
        return repo

    def state(self, repo: Optional[Path]) -> tuple:
        """Return the ignore file text and, for a repository, its index.

        The hook only decides; it must never change the index or the ignore
        file, whether it blocks the call or not.
        """
        index = self.git(repo, "ls-files", "--stage") if repo else ""
        return self.ignore.read_text(encoding="utf-8"), index

    def runChecked(self, hook: str, payload: object, repo: Optional[Path] = None) -> tuple:
        """Run the hook and fail the suite when the run changed the stored state."""
        before = self.state(repo)
        outcome = runHook(hook, payload, self.env)
        if self.state(repo) != before:
            raise RuntimeError(f"the hook changed the ignore file or the index of {repo}")
        return outcome


def hookCommand(hook: str) -> list:
    """Return the argv that runs a hook: a .py file through python3, else the binary."""
    path = os.path.abspath(hook)
    if path.endswith(".py"):
        return [sys.executable, "-I", path]
    return [path]


def bashPayload(command: str, cwd: object) -> dict:
    """Return a Bash PreToolUse payload."""
    return {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(cwd)}


def runHook(hook: str, payload: object, env: dict) -> tuple:
    """Return (exit code, stderr, seconds); exit code None means the hook outlived the timeout.

    A payload that is not a str is sent as JSON; a str is sent as given.
    """
    data = payload if isinstance(payload, str) else json.dumps(payload)
    start = time.monotonic()
    proc = subprocess.Popen(
        hookCommand(hook), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, env=env, start_new_session=True,
    )
    try:
        _, stderr = proc.communicate(data, timeout=HOOK_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        proc.communicate()
        return None, "", time.monotonic() - start
    return proc.returncode, stderr, time.monotonic() - start
