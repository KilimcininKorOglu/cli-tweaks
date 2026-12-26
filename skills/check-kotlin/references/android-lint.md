# Android Lint (deep scan only)

```bash
./gradlew --no-daemon --continue lintDebug > "$RUNDIR/lint.log" 2>&1 ; echo "lint exit: $?"
find . -path '*/build/reports/*' -name 'lint-results*.xml'
```
Read every module's XML report. Lint aborts the build (exit 1, "Lint found
errors in the project; aborting build") when it finds an error, but still writes
the reports; `--continue` lets the other modules run. Exit 1 with reports is a
finding; exit 1 without reports is a tool error to read in `$RUNDIR/lint.log`.
When the project has no `debug` build type, list the lint tasks with
`./gradlew tasks --all | rg 'lint[A-Z]'` and run the one for the variant the CI
builds.
