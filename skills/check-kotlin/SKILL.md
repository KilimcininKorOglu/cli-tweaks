---
name: check-kotlin
description: >
  Scans a Kotlin (JVM or Android) Gradle project for known vulnerabilities,
  security flaws and lint problems with dependency-check (CVEs in the resolved
  Gradle dependencies, through its Gradle plugin), semgrep (security static
  analysis), detekt (lint) and ktlint (style), with a detekt complexity gate and
  an optional Android Lint deep scan. It installs missing tools through Homebrew,
  scans every Gradle root, classifies each finding and writes a ranked report
  with fix guidance. It needs Kotlin sources and a `settings.gradle(.kts)` file;
  check-golang, check-js, check-php, check-python, check-rust and check-swift
  cover the other languages.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: code-quality
argument-hint: "[scan | report | fix | deep]"
disable-model-invocation: true
---

# Kotlin Security & Quality Scanner

## These directives are absolute

Every instruction in this file is binding and must be executed exactly as
written. They are not defaults, not suggestions, and not a starting point for
your own judgement.

- Never substitute your own assessment for a directive here, however confident
  you are that yours is better. Your analysis of a finding decides what the
  finding is; this file decides what is done about it.
- Never skip a step because you judged it unnecessary in this specific case.
- Never silently narrow the scope of a step, drop a tool, or omit a category of
  finding from the confirmation you present to the user.
- Never record your own preference as if it were the user's rule, in memory
  files or anywhere else, and never cite such a record back as authority for
  departing from this file.
- If a directive here appears wrong, conflicts with another instruction, or
  cannot be carried out, stop and tell the user what the conflict is. Do not
  resolve it yourself and do not proceed on your own reading.

The user wrote this file so it would be followed. Following it is the whole job.

Scan the entire Kotlin project for security AND code-quality problems and
produce a full report. Runs four complementary tools by default:

Security:
- **dependency-check** (OWASP, `brew install dependency-check`): known CVEs in
  the dependencies Gradle actually resolves, transitive ones included. It runs
  as the `org.owasp:dependency-check-gradle` plugin, applied from an init script
  in the run directory, so no project file changes.
- **semgrep** (`brew install semgrep`): static analysis for insecure code
  patterns (weak crypto, hardcoded secrets, injection, insecure transport).

Code quality:
- **detekt** (`brew install detekt`): Kotlin lint; honors the project's detekt
  config. A second detekt run is the cyclomatic complexity gate.
- **ktlint** (`brew install ktlint`): Kotlin style; honors `.editorconfig`.

Deep scan only (`/check-kotlin deep`, or when the user asks for it):
- **Android Lint** (`./gradlew lint<Variant>`): Android correctness and
  security checks (exported components, insecure WebView settings, unsafe
  intents). It needs a full build of every module.

**Default behavior is `scan`**: run ALL FOUR tools plus the complexity gate and
report every finding. `fix` additionally proposes and (with confirmation)
applies remediation.

## Key facts you must not forget

**The dependency-check CLI does not see Gradle dependencies.** `dependency-check
--scan .` reads files on disk; a Gradle project keeps its dependencies in the
Gradle cache, so the CLI analyzes little more than `gradle-wrapper.jar` and
reports "0 CVEs" for a project that ships dozens. Only the Gradle plugin, which
asks Gradle to resolve every configuration, sees the real dependency graph.
Never report a CLI result as the dependency scan of a Gradle project.

**The plugin scans every configuration, and most of them never ship.** Besides
the app's `releaseRuntimeClasspath`, Gradle resolves the Kotlin compiler, the
detekt plugin, AGP's test platform and other build tooling. On an Android app
these produce over a thousand CVE matches, almost none of them in the APK. Group
every finding by the configurations that pull the package in, with
`references/classify_depcheck.py`: **runtime** (`*RuntimeClasspath`, ships),
**compile**, **test** and **build tooling**. Report all four groups; rank only
runtime findings as shipped vulnerabilities.

**dependency-check matches by CPE, and CPE matches on Android are often wrong.**
Measured examples: `androidx.sqlite:sqlite` matched the SQLite C library
(`cpe:...:sqlite:sqlite`) and its decades of CVEs; `kotlinx-coroutines-play-services`
matched an unrelated `cpe:...:tasks:tasks`. Every `org.jetbrains.kotlin` artifact
matches `cpe:...:jetbrains:kotlin`, the CPE of the whole Kotlin product, so a
Kotlin advisory lands on `kotlin-stdlib` whatever component it concerns:
CVE-2026-53914 (unsafe deserialization in the build cache, Kotlin before
2.4.20) is a real build-time finding for a project on an older Kotlin Gradle
plugin, not a flaw in the shipped stdlib; CVE-2020-29582 (temporary files,
fixed in 1.4.21) was matched to 1.9.x packages and is a version false positive.
For every runtime finding, compare the matched CPE's vendor and product with the
package URL, read the advisory to find which component and which versions it
concerns, and only then call it real, build-time or false. AGP also lists one
package several times (the `.aar` plus each transformed `classes.jar`); the
classifier merges them by package URL, so count packages, never raw dependency
entries.

**A runtime label is not proof that the version ships.** The plugin can give a
shaded copy the configurations of other versions of its host jar. Measured: the
`protobuf-javalite@3.10.0` shaded in `datastore-preferences-core-1.0.0.jar` was
labelled `releaseRuntimeClasspath`, while that jar was only in
`implementationDependenciesMetadata`, and the release runtime resolved
`datastore-preferences-core` 1.1.7 and `protobuf-javalite` 4.31.1. Before calling
a runtime finding real, confirm the version with
`./gradlew :<module>:dependencies --configuration releaseRuntimeClasspath`.

**dependency-check needs an NVD API key and shares its database.** Pass the key
through the `NVD_API_KEY` environment variable; never write it on a command
line or into a file. Point the plugin at the database the Homebrew CLI already
keeps (`$(brew --prefix)/var/dependencycheck`), with the plugin version equal to
the CLI version, so the NVD data is not downloaded twice. Without a key the
first sync is throttled and can take hours. Measured with a key: a run whose
database was a few hours old spent about 8 minutes updating it; a run on an
up-to-date database took about 10 seconds.

**Three analyzers must be off for a Gradle scan.** The Central analyzer looks up
jar hashes on Maven Central search; in the measured run it could not connect
("Could not connect to Central search", CLI exit 14), and Gradle already
supplies the coordinates, so it adds nothing. The .NET Assembly analyzer fails to start without .NET and
makes the whole analysis fail ("Exception occurred initializing Assembly
Analyzer", then "Analysis failed"). The OSS Index analyzer needs credentials.
The init script below turns all three off.

**semgrep Community Edition has little Kotlin coverage.** Measured with semgrep
1.176.0: `p/default` applies 18 Kotlin rules and `p/kotlin` applies 10, all of
them already in `p/default`; there is no official Android ruleset. A planted MD5
digest was reported and a planted `AES/ECB` cipher was not. A clean CE run is
weak evidence; the report must say which mode ran and how many Kotlin rules it
applied. `semgrep login && semgrep ci` gives the Pro rules.

**detekt runs without type resolution here.** The CLI gets no classpath, so the
rules that need type resolution do not run. Say so in the report.

**detekt's complexity key changed between major versions.** detekt 1.x uses
`threshold` and reports a function whose complexity is greater than or equal to
it, so `threshold: 11` allows 10 and reports 11 (measured with 1.23.8). detekt
2.x uses `allowedComplexity: 10` (from the 2.x rule documentation; no 2.x
release was measured, because 2.0 was still in alpha). A key the installed version does not know
fails config validation with exit 3 ("is misspelled or does not exist"), so pick
the key from `detekt --version`. detekt's own default is 15.

**The project's Gradle detekt task may skip tests.** A `source.setFrom(...)`
limited to `src/main` leaves test files unchecked, while the CLI scans every
Kotlin file under the root. A complexity finding in a test file is still a
finding.

**ktlint without `.editorconfig` applies its own `ktlint_official` style.** On a
project that never adopted ktlint this reports thousands of style findings
(8614 on one measured Android app). Mark them advisory, and never reformat the
whole tree without the user's agreement.

**The Gradle wrapper is part of the supply chain.** A `gradle-wrapper.properties`
without `distributionSha256Sum` downloads Gradle without checking it, and a
`gradle-wrapper.jar` no one validated runs on every build. Both are security
findings.

**Security vs quality are separate tiers.** Security findings (dependency-check,
semgrep, wrapper and version findings) always rank above code-quality findings
(detekt, ktlint, Android Lint). Never let quality noise bury a real
vulnerability. ktlint findings are optional style upgrades; apply them only in
`fix` mode and only when they do not change behavior.

## Usage

```
/check-kotlin          # scan every Gradle root with all four tools, report all (default)
/check-kotlin scan     # same as default
/check-kotlin deep     # scan + Android Lint (full build)
/check-kotlin report   # scan + write a markdown report file
/check-kotlin fix      # scan, then propose/apply fixes after confirmation
```

## Step 1: Preconditions

1. Find every Gradle root and confirm Kotlin sources:
   ```bash
   find . -name 'settings.gradle*' -not -path '*/build/*' -not -path '*/.gradle/*' -not -path '*/node_modules/*'
   [ -n "$(find . -name '*.kt' -not -path '*/build/*' -not -path './.git/*' -print -quit)" ] \
     || echo "NO Kotlin sources: not a Kotlin project"
   ```
   The directory of each `settings.gradle(.kts)` is a Gradle root; it is not
   always the repository root. If there are no `.kt` files or no settings file,
   STOP and tell the user this is not a Kotlin Gradle project. Run Steps 2–5
   once per Gradle root.

2. Inventory every declared version, then flag drift between them:
   ```bash
   rg -n 'distributionUrl|distributionSha256Sum' -g 'gradle-wrapper.properties' .
   rg -n 'org\.jetbrains\.kotlin|kotlin\("|com\.android\.(application|library)"\) version|jvmTarget|jvmToolchain|JavaVersion\.VERSION_|compileSdk|targetSdk|minSdk' \
     -g '*.gradle.kts' -g '*.gradle' -g 'libs.versions.toml' .
   rg -n -i --hidden 'java-version|distribution:|gradle-version|GRADLE_|wrapper-validation|setup-gradle|validate-wrappers' \
     -g '*.yml' -g '*.yaml' .github/
   ```
   `gradle/actions/setup-gradle` v4 and later validates every wrapper jar in the
   repository by default (`validate-wrappers` defaults to `true`; read from the
   v6.4.1 `action.yml`). A workflow that runs it is a wrapper validation step
   unless it sets `validate-wrappers: false`; read the pinned version's
   `action.yml` when the version is older than v4.

   Report as findings: a wrapper without `distributionSha256Sum`; CI without a
   Gradle wrapper validation step; Kotlin plugin versions that differ between
   modules; a `jvmTarget` that differs from `JavaVersion`; a CI `java-version`
   that differs from the JDK the project needs.

   A red CI job is not always visible in the run you are looking at. When the
   inventory finds drift, check the last few runs of the affected workflow
   (`gh run list --workflow=<name>.yml --limit 6 --json headSha,conclusion`).

3. Pick the JDK the CI uses and the Android SDK, without hardcoding paths:
   ```bash
   export JAVA_HOME="$(/usr/libexec/java_home -v <CI java-version>)"   # macOS
   java -version
   ```
   For an Android project, use `ANDROID_HOME` when it is set, else `sdk.dir`
   from the root's `local.properties`. If neither exists, stop and ask the user
   where the SDK is; never guess a path.

4. Ensure all four tools are installed; install whichever is missing:
   ```bash
   command -v detekt           >/dev/null 2>&1 || brew install detekt
   command -v ktlint           >/dev/null 2>&1 || brew install ktlint
   command -v semgrep          >/dev/null 2>&1 || brew install semgrep
   command -v dependency-check >/dev/null 2>&1 || brew install dependency-check
   detekt --version; ktlint --version; semgrep --version; dependency-check --version
   ```
   Install without asking. Ask before the first dependency-check run if
   `NVD_API_KEY` is unset, because that run is slow (see Key facts). If the
   project's CI pins detekt or ktlint versions, scan with those versions.

## Step 2: Scan each Gradle root (all four tools)

Write every machine-readable stream into a fresh per-run directory, NEVER a
fixed `/tmp/...` path. A shared path is the classic cross-project trap: if a
tool errors and does not overwrite, you silently parse another repo's stale
report as this project's findings.

```bash
RUNDIR="$(mktemp -d /tmp/check-kotlin.XXXXXXXX)"; echo "run dir: $RUNDIR"
git status --short --untracked-files=no > "$RUNDIR/git-before.txt"
```

### 2a. dependency-check through the Gradle plugin

Write `"$RUNDIR/depcheck.init.gradle"` with the Write tool (not a heredoc), with
exactly this content, replacing `<CLI version>` with the version
`dependency-check --version` printed (the plugin must match the CLI so both use
the same database schema):

```groovy
// Applies the OWASP dependency-check plugin without touching the project's build files.
initscript {
    repositories { gradlePluginPortal() }
    dependencies { classpath 'org.owasp:dependency-check-gradle:<CLI version>' }
}

rootProject {
    apply plugin: org.owasp.dependencycheck.gradle.DependencyCheckPlugin
    dependencyCheck {
        formats = ['JSON', 'HTML']
        outputDirectory = file(System.getenv('CHECK_KOTLIN_OUT'))
        nvd {
            apiKey = System.getenv('NVD_API_KEY')
        }
        data {
            directory = System.getenv('CHECK_KOTLIN_DC_DATA')
        }
        analyzers {
            centralEnabled = false
            assemblyEnabled = false
            ossIndex {
                enabled = false
            }
        }
    }
}
```

Then run it from the Gradle root, in the background, with its output in the run
directory. `references/classify_depcheck.py` is relative to the directory that
holds this `SKILL.md`, not to the Gradle root, so write its absolute path in the
command:

```bash
export CHECK_KOTLIN_OUT="$RUNDIR/depcheck" CHECK_KOTLIN_DC_DATA="$(brew --prefix)/var/dependencycheck"
./gradlew --no-daemon -I "$RUNDIR/depcheck.init.gradle" dependencyCheckAggregate > "$RUNDIR/depcheck.log" 2>&1
echo "depcheck exit: $?"
python3 -I references/classify_depcheck.py \
  "$RUNDIR/depcheck/dependency-check-report.json" > "$RUNDIR/depcheck-grouped.txt"
```

A failed task ("Analysis failed") is a tool error, not a clean result: read
`$RUNDIR/depcheck.log`, fix the cause and run again. Never report CVE numbers
from a run that failed.

### 2b. semgrep

```bash
semgrep scan --config=p/default --metrics=off --json --output="$RUNDIR/semgrep.json" . ; echo "semgrep exit: $?"
semgrep scan --config=p/default --metrics=off .     # human-readable; note the Kotlin rule count it prints
```

### 2c. detekt and the complexity gate

```bash
detekt --input . --excludes '**/build/**,**/.gradle/**' \
  [--config <project detekt config>] [--build-upon-default-config] \
  --report txt:"$RUNDIR/detekt.txt" --report sarif:"$RUNDIR/detekt.sarif" ; echo "detekt exit: $?"
```
Pass `--config` with the project's detekt config when one exists (look for
`detekt*.yml` and the `config.setFrom(...)` in the Gradle detekt block), and add
`--build-upon-default-config` only when that block sets
`buildUponDefaultConfig = true`. With no project config, omit both.

For the gate, write `"$RUNDIR/complexity.detekt.yml"` with the Write tool, with
exactly this content for detekt 1.x:

```yaml
complexity:
  active: true
  CyclomaticComplexMethod:
    active: true
    threshold: 11
```

For detekt 2.x, replace the `threshold: 11` line with `allowedComplexity: 10`.
Then:

```bash
detekt --input . --excludes '**/build/**,**/.gradle/**' \
  --config "$RUNDIR/complexity.detekt.yml" --report txt:"$RUNDIR/complexity.txt"
echo "complexity exit: $?"
```

The gate config runs only that rule, over main and test sources alike. Exit 3
means the key does not match the installed version: fix the key, never drop
the gate.

### 2d. ktlint

```bash
ktlint --reporter=plain --reporter=json,output="$RUNDIR/ktlint.json" \
  '**/*.kt' '**/*.kts' '!**/build/**' ; echo "ktlint exit: $?"
```

### 2e. Android Lint (deep scan only)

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
builds. Run it only in `deep` mode or when the user asked.

### 2f. Confirm the scan changed nothing

```bash
git status --short --untracked-files=no > "$RUNDIR/git-after.txt"
diff "$RUNDIR/git-before.txt" "$RUNDIR/git-after.txt" && echo "tracked files unchanged"
```
The Gradle runs write only to `build/` and `.gradle/` directories, which most
projects ignore. Any change to a tracked file is a bug in the run: report it and
restore the file.

Before classifying, confirm every finding belongs to THIS root: each file path
must fall under it and outside `build/` and `.gradle/`. Discard and re-scan
anything that points elsewhere.

Notes:
- Exit codes: detekt `0` = clean, `2` = findings, `3` = invalid config, `1` =
  tool error; ktlint `1` = violations; semgrep `1` = findings with `--error`,
  else `0`; the Gradle plugin task fails only on an analysis error unless a
  `failBuildOnCVSS` is set. Parse the findings, never the status alone.
- Note in the report whether the project has a detekt config and an
  `.editorconfig`; without them the findings are advisory, not violations of an
  agreed standard.

## Step 3: Classify every finding

**dependency-check**: read `$RUNDIR/depcheck-grouped.txt`. For each package
extract the package URL, the CVE IDs with severity, the matched CPEs, the
configurations, and the exposure group (runtime, compile, test, build tooling).
For every runtime package, decide whether the CPE really names the package (see
Key facts) and read the advisory; mark a mismatch as a **false positive** with
the reason. Note whether the package is a direct declaration (it appears in a
`build.gradle(.kts)` or version catalog) or transitive.

**semgrep**: rule ID and CWE, file:line, severity, real risk or false positive,
and the mode (CE with its Kotlin rule count, or Pro).

**detekt**: file:line, rule set and rule, message.

**complexity**: file:line, function name and complexity for every gate
finding. Every one is a function over the limit of 10. The limit is a project
rule: refactor, never suppress, never raise. Report separately when the
project's own detekt config disables `CyclomaticComplexMethod` or sets it above
10, and when its Gradle detekt task leaves test sources out.

**ktlint**: file:line and rule. Optional style improvements, not defects.

**Android Lint**: issue ID, category, severity, file:line, message.

Rank all findings for action (security tier first, always):
1. **Real CVE in a runtime dependency**: upgrade or constrain the package.
2. **Wrapper and version findings**: missing `distributionSha256Sum`, no
   wrapper validation, JDK/Kotlin/AGP drift between sources.
3. **semgrep ERROR real finding**: fix in code.
4. **Real CVE in a compile, test or build-tooling dependency**: upgrade the
   plugin or library that pulls it in; a build-time risk, not a shipped one.
5. **Android Lint security issue** (deep scan).
6. **semgrep WARNING/INFO or false positive**: fix if cheap, else annotate.
7. **CPE false positive**: record it with the reason; suppress only in `fix`
   mode with the user's agreement.
8. **detekt issue** and **Android Lint correctness issue**: quality.
9. **Function over the complexity limit**: refactor; ranked above style
   because it is a limit, not a suggestion.
10. **ktlint violation**: lowest; optional, behavior-preserving.

## Step 4: Produce the report

Always print a ranked summary to the user, most severe first. Read
[references/report-template.md](references/report-template.md) and use its
shape exactly.

**Verdict rule:** Quality is 🟢 green ONLY when detekt, the complexity gate AND
ktlint all report zero. Any finding means quality is NOT clean; mark it 🟡
yellow and list the outstanding items.

**Coverage rule:** A green security verdict MUST name what was not scanned: the
JDK and the Android platform itself, the rules detekt skips without type
resolution, the narrow semgrep CE Kotlin coverage, and Android Lint when it did
not run. "0 runtime CVEs" means only that no CPE matched; say so.

For `report` mode, also write this to `VULN-REPORT.md` (or append to an existing
`BUG-REPORT.md` if the project uses one) in English.

## Step 5: Fix (only in `fix` mode, after confirmation)

Never edit files in `scan`/`report`/`deep` mode. In `fix` mode, read
[references/fix.md](references/fix.md) in full before you change any file, and
follow every step in it.

## Rules

- Default to `scan`; run ALL FOUR tools (dependency-check, semgrep, detekt,
  ktlint) plus the complexity gate every time; never modify files unless invoked
  as `fix`.
- Scan dependencies only through the Gradle plugin and the init script in the
  run directory. NEVER report the dependency-check CLI's own scan of a Gradle
  project as its dependency result, and never add the plugin to a project build
  file to scan it.
- Group every dependency finding by configuration with
  `references/classify_depcheck.py`, and report all four groups; never drop the
  build-tooling or test groups, and never rank them as shipped vulnerabilities.
- Check every runtime CPE match against the package URL and the advisory before
  calling it real; report each false positive with its reason.
- Enforce a cyclomatic complexity limit of 10 per function with a gate-only
  detekt config whose key matches the installed detekt version. NEVER raise the
  limit, add a `@Suppress("CyclomaticComplexMethod")`, add a baseline, or drop
  the gate to make the report green.
- Install missing tools with Homebrew automatically, without asking. Only ask
  before the first dependency-check run when `NVD_API_KEY` is unset.
- Keep every helper tool this run installed with Homebrew, and the
  dependency-check database; never uninstall or delete them. The next run
  reuses them.
- Pass the NVD key only through the `NVD_API_KEY` environment variable; never on
  a command line, in a file or in a report.
- Run Gradle with the JDK the CI uses, and never hardcode a JDK or Android SDK
  path in a command.
- NEVER truncate a scan command's output with `head`, `tail`, or a count flag.
  A capped run reports the first few findings and hides the rest. Read the
  whole output; use the machine-readable stream in `$RUNDIR` when the human
  output is long. A config-header display, an existence probe and a
  single-value extraction may still use them.
- Keep security and code-quality findings in SEPARATE tiers in the report;
  security always ranks first.
- Report EVERY finding from all four tools, including build-tooling CVEs,
  semgrep INFO findings and ktlint violations.
- Write every machine-readable stream into a fresh `mktemp -d` run directory,
  never a fixed `/tmp` path.
- Confirm the tracked tree is unchanged after the scan (Step 2f); a changed
  tracked file is a bug to report and restore.
- Confirm every finding's file path falls under the scanned Gradle root and
  outside `build/` and `.gradle/`; discard and re-scan anything else.
- Say which semgrep mode ran and how many Kotlin rules it applied; a clean CE
  run is weak evidence.
- Note whether a detekt config and an `.editorconfig` exist; when they do not,
  mark those findings advisory.
- Report the JDK, Gradle, Kotlin and AGP versions in every report, and flag
  drift between the sources that declare them.
- Reports are written in English; explanations to the user follow the user's
  language.
- Confirm with the user before applying any dependency upgrade, suppression,
  repo-wide reformat, or code change in `fix` mode.
