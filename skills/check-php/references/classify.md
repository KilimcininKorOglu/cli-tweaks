# Classify every finding

**composer audit**: for each advisory extract:
- **ID** (e.g. `CVE-YYYY-NNNNN` / `GHSA-xxxx-xxxx-xxxx`) and its advisory link.
- **Package** and whether it is a direct requirement or transitive. Resolve the
  path with `composer why <package>`.
- **Version in use** and **patched version**.
- **Tree**: production (`require`) or development (`require-dev`). The `--no-dev`
  run tells you which ship. Label them separately.
- **Severity** as reported, and whether the fix needs a major bump.

**Progpilot**: each JSON entry carries `vuln_name` (`sql_injection`, `xss`,
`file_inclusion`, `path_traversal`, …), `vuln_cwe`, `source_name`/`source_file`/
`source_line` and `sink_name`/`sink_file`/`sink_line`. For each one:
- Read the SINK line and the guard above it from the file. Progpilot does not
  model `exit()`, `in_array()` whitelists or `preg_replace()` strips, so a page
  that refuses bad input still appears here.
- Name the guard that closes a false positive, or state that none exists.
- `source_name` and `source_file` can be arrays when several sources reach one
  sink; handle both shapes when you parse the JSON.

**Semgrep**: each result carries `check_id`, `path`, `start.line` and
`extra.message`. `extra.lines` is unusable (`requires login`), so:
- Read the reported line range from the file yourself; that snippet is the
  evidence, not the tool's output.
- Classify each one as: escaped (`htmlspecialchars`/`htmlentities`), cast
  (`(int)`/`intval`), JSON output (`json_encode` with a JSON content type),
  bound parameter, or UNGUARDED.
- Report the raw count AND the count that survives the superglobal filter from
  the Key facts. A finding that echoes a database column rather than a
  superglobal is a stored-XSS candidate and belongs in its own group, not in the
  reflected set.

**PHPStan**: for each error extract file:line, the message, and the
**identifier** when present (e.g. `argument.type`, `return.missing`). Record the
**level** that produced it; a level 9 finding is not comparable to a level 1
finding.

**Rector**: for each proposed change extract file:line and the rule that fired
(e.g. `AddVoidReturnTypeRector`, `ReadOnlyPropertyRector`). These are optional
improvements, not defects. Record which rule sets are configured in `rector.php`.

**PHPMD codesize**: for each `CyclomaticComplexity` violation extract file:line,
the class and method name, and the reported complexity. Every one is a method
over the limit of 10. Unlike a Rector suggestion this is NOT optional: the limit
is a project rule, and a method above it must be refactored into smaller
single-responsibility methods, never suppressed and never given a raised
threshold. The same ruleset also reports `NPathComplexity` and `ExcessiveMethodLength`;
report those alongside it.

## Ranking

Rank all findings by severity for action (security tier first, always):
1. **Production CVE (`require`)**: highest; ships to production.
2. **Injection reaching a dangerous sink**: Progpilot `sql_injection`,
   `command_injection`, `file_inclusion`, `path_traversal`, or the Semgrep
   equivalent, with no guard on the line; fix in code.
3. **XSS**: Progpilot `xss` or an unguarded Semgrep `echoed-request`; fix in
   code.
4. **Dev-only CVE (`require-dev`)**: build/CI supply-chain risk.
5. **Taint false positive**: sanitize properly if cheap, else record the guard
   that closes it.
6. **End-of-life PHP branch or version drift**: standing security exposure.
7. **PHPStan error**: quality; fix in code (higher levels first).
8. **Method over the complexity limit (PHPMD `CyclomaticComplexity` > 10)**:
   quality; refactor into smaller methods. Ranked above Rector because it is a
   limit, not a suggestion.
9. **Rector suggestion**: lowest; optional idiom upgrade, behavior-preserving.
