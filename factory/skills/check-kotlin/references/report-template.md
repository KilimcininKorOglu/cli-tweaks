# check-kotlin: Report template

Print the ranked summary in this shape, most severe first:

```
# Kotlin security & quality report — <rootProject.name>
Runtime: JDK <X>, Gradle <X.Y.Z> (wrapper), Kotlin <X.Y.Z>, AGP <X.Y.Z | none>   jvmTarget: <N>   CI java-version: <N>
Context: Gradle roots: <dirs>   Wrapper checksum: <distributionSha256Sum present | missing>   detekt config: <path | defaults>   .editorconfig: <yes | no>
Security  — dependency-check: N CVEs (R runtime, C compile/test, B build tooling)   semgrep: P (Q real) [CE|Pro, K Kotlin rules]
Quality   — detekt: L issues   complexity: X over limit   ktlint: S violations   Android Lint: <A issues | not run>

# === SECURITY (fix first) ===

## dependency-check — CVEs (plugin run through an init script)
### CVE-YYYY-NNNNN — <group:artifact>@<ver> [CVSS 9.8 CRITICAL]
- Configurations: releaseRuntimeClasspath (ships in the app)
- Direct dependency in <module>/build.gradle.kts | transitive through <group:artifact>@<ver>
- Fixed in: <ver>   Fix: raise the version, or constrain the transitive one

## Version and supply-chain findings
- gradle-wrapper.properties has no distributionSha256Sum (the wrapper download is not verified)
- <source> declares JDK/Kotlin/AGP <X>, but <other source> declares <Y>

## semgrep — findings
### <rule-id> (CWE-NNN) — <file>:<line> [ERROR|WARNING]
- <what is unsafe> → <fix>

# === CODE QUALITY (lower priority) ===

## detekt (config: <path> | defaults; no type resolution)
- [<RuleSet>:<Rule>] <file>:<line> — <message>

## complexity — functions over the limit of 10
- <file>:<line> — <function> has a cyclomatic complexity of <N> (refactor)
(note when the project's detekt config disables CyclomaticComplexMethod or sets it above 10)

## ktlint (style: <ktlint_official | android_studio | intellij_idea>, from .editorconfig | defaults)
- <file>:<line> — <rule>

## Android Lint (deep scan only)
- [<id>] <file>:<line> [<severity>] — <message>

## Verdict
Security: <🟢 green ONLY if 0 open runtime CVEs (a CPE false positive stays open until a suppression closes it) AND semgrep 0 AND no wrapper or version finding | 🔴 red: list fixes — and state what had no coverage>
Quality:  <🟢 green ONLY if detekt 0 AND complexity 0 AND ktlint 0 | 🟡 yellow: L lint, X over limit, S style>
```
