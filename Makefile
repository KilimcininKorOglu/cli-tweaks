PYTHON ?= python3
LIZARD ?= lizard

HOOKS_PY := claude/hooks/git-protect.py factory/hooks/git-protect.py
SUITES := tests/git-protect/read_probe.py tests/git-protect/test_fix.py tests/git-protect/test_anchor.py

.PHONY: test test-python lint

test: lint test-python

# Every behavior suite against every Python hook copy.
test-python:
	$(PYTHON) -m py_compile claude/hooks/*.py factory/hooks/*.py
	@set -e; for hook in $(HOOKS_PY); do \
		for suite in $(SUITES); do $(PYTHON) -I $$suite $$hook; done; \
	done

# Cyclomatic complexity stays at 10 or below in every function.
lint:
	$(LIZARD) -C 10 -w claude/hooks factory/hooks tests
