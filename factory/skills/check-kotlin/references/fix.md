# check-kotlin: Fix mode

Read this file only in `fix` mode, after the scan and the report are complete.
Never edit files in `scan`/`report`/`deep` mode.

A `fix` run repairs one finding class after another. A finished finding is a
checkpoint, not an ending: continue to the next finding in the same turn. A
decision the run genuinely needs from the user, such as a major-version bump
below, still ends the turn.

## Runtime CVEs in a direct dependency
Raise the version where the project declares it (`build.gradle(.kts)` or
`gradle/libs.versions.toml`) to the release the advisory names as fixed. A bump
within the same major is proposed with its changelog; a major bump is proposed
one package at a time, naming the breaking change and the migration, and the
user decides.

## Runtime CVEs in a transitive dependency
Prefer upgrading the direct dependency that pulls it in to a release that
already uses the fixed version. When no such release exists, and only with the
user's agreement, add a dependency constraint in the module that ships it:
```kotlin
dependencies {
    constraints {
        implementation("<group>:<artifact>:<fixed version>") {
            because("<CVE id>: <one-line reason>")
        }
    }
}
```
Record in the report that the constraint pins a package against its parent's
declared version and must be revisited when the parent ships a fix.

After every dependency change, confirm the new version really resolved:
```bash
./gradlew :<module>:dependencyInsight --dependency <artifact> --configuration releaseRuntimeClasspath
```

## CPE false positives
Never "fix" a false positive by upgrading. With the user's agreement, suppress it
by package URL in a `dependency-check-suppressions.xml` at the Gradle root, one
`<suppress>` per package and CVE, each with a `<notes>` line that states why the
CPE does not name the package:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<suppressions xmlns="https://jeremylong.github.io/DependencyCheck/dependency-suppression.1.3.xsd">
  <suppress>
    <notes>androidx.sqlite is the Jetpack wrapper, not the SQLite C library the CPE names.</notes>
    <packageUrl regex="true">^pkg:maven/androidx\.sqlite/sqlite(-framework)?@.*$</packageUrl>
    <cpe>cpe:/a:sqlite:sqlite</cpe>
  </suppress>
</suppressions>
```
Then add `suppressionFile = '<absolute path>'` inside the `dependencyCheck` block
of the run's init script and re-run. A suppression never covers a whole vendor
or every CVE of a package that is really affected.

## Build-tooling and test CVEs
Upgrade the Gradle plugin, test library or tool that pulls the package in
(Kotlin Gradle plugin, AGP, detekt plugin, test runner). These never ship in the
app, so they are proposed after the runtime fixes and never force a major bump
on their own.

## Wrapper and version findings
- Missing `distributionSha256Sum`: take the checksum from the official file
  `https://services.gradle.org/distributions/gradle-<version>-<bin|all>.zip.sha256`
  for the exact distribution in `distributionUrl`, add the line, and run
  `./gradlew --version` to prove Gradle accepts it.
- No wrapper validation in CI (no `gradle/actions/setup-gradle` v4+ with
  `validate-wrappers` left on, and no `wrapper-validation` step): add the
  official wrapper validation step to the
  workflow that builds the project.
- JDK, Kotlin or AGP drift: align every source the Step 1 inventory found (each
  module's plugin version, `jvmTarget` with `JavaVersion`, the CI
  `java-version`), then re-run the inventory and confirm none still differs.

## semgrep findings
- **Real finding**: fix the code — a SHA-256 or stronger digest instead of
  MD5/SHA-1, an authenticated cipher mode (`AES/GCM/NoPadding`) instead of ECB,
  secrets moved out of source into the environment or the Android Keystore and
  the exposed value rotated, parameterized queries.
- **False positive** (proven safe but semgrep cannot see the guard): add
  `// nosemgrep: <rule-id>` on the flagged line WITH a justification comment
  above it. Never disable a rule globally to hide a real finding.
- Re-run semgrep until it reports 0.

## detekt issues
Fix in code following each rule's guidance. Do not silence a rule unless the
finding is a proven false positive, and then scope `@Suppress("<Rule>")` to the
single declaration with a comment that gives the reason. Never add a baseline
file or a config change to hide a real finding.

## Functions over the complexity limit
Refactor each function the gate reported into smaller single-responsibility
functions: extract the branches of a long `if`/`when` chain into named
functions, lift error handling out of the happy path, and split functions that
do two jobs. NEVER raise the threshold, add `@Suppress("CyclomaticComplexMethod")`,
add a baseline, or drop the gate to make the report green. Re-run the gate until
it reports nothing.

## ktlint violations
Apply ONLY when behavior-preserving and the user wants the style upgrade:
```bash
ktlint --format <files>
```
Format only the files the user agreed to. If the project has no `.editorconfig`,
ask before formatting more than the files this run changed; a repo-wide reformat
destroys `git blame`. Review the diff before committing.

## Android Lint issues (deep scan)
Fix security issues in code or the manifest (an exported component without a
permission, a WebView with JavaScript and file access, a `PendingIntent` without
an immutability flag). Never add a `lint.xml` `ignore` or a baseline to hide a
real issue.

## Prove the fix
A dependency bump changes runtime behavior, so a green scanner is not enough.
From each Gradle root, with the JDK the CI uses, run the test and build tasks the
project's CI runs (read them from the workflow; for example `test assembleDebug`
on an Android app, `build` on a JVM project, which runs the tests too), then:
```bash
./gradlew --no-daemon <the CI's test and build tasks>   # must pass
./gradlew --no-daemon -I "$RUNDIR/depcheck.init.gradle" dependencyCheckAggregate
python3 -I <skill directory>/references/classify_depcheck.py "$RUNDIR/depcheck/dependency-check-report.json"   # same path as the SKILL.md classifier step
semgrep scan --config=p/default --metrics=off .
detekt --input . --excludes '**/build/**,**/.gradle/**' --config "$RUNDIR/complexity.detekt.yml"
ktlint '**/*.kt' '**/*.kts' '!**/build/**'
```
Expect passing tests and build, no real runtime CVE left, semgrep 0, an empty
complexity gate, and no remaining finding the user agreed to fix. Keep every
helper tool this run installed with Homebrew and the dependency-check database;
never uninstall or delete them. Name the tools the run added in the report.
