# Fix recipes

### Direct dependency vulnerabilities
```bash
cargo update -p <crate> --precise <patched-version>
# or raise the requirement in Cargo.toml when the patch needs a semver bump:
cargo add <crate>@<patched-version>
```

### Transitive dependency vulnerabilities
The vulnerable crate is usually not yours to bump. Find the parent first:
```bash
cargo tree -i <vulnerable-crate>
```
Then upgrade the intermediate dependency that pins it. Only when no parent
release exists should you force the resolution with a `[patch]` section or
`cargo update -p <crate> --precise`, and say clearly in the report that this
pins a transitive crate against its parent's declared range.

### Rust toolchain drift
The fix is a version bump, not a code change. Raise the Rust version everywhere
the Step 1 inventory found it:
- `rust-toolchain.toml`: the `channel` (the floor CI resolves to)
- `Cargo.toml`: `rust-version` (the MSRV), when the bump raises it
- `Dockerfile`: the `rust:X.Y` base image tag
- CI workflows: the toolchain action in EVERY `.github/workflows/*.y*ml` (ci,
  release, and any other), not just one; prefer a committed
  `rust-toolchain.toml` that the action reads so they cannot drift

After raising the floor, re-run the Step 1 inventory and confirm no source still
names a version below it. A bump that misses one source is silent in the scan
output but red in CI on every push that follows.

### Yanked crates
Re-resolve so the lockfile stops referencing a withdrawn release:
```bash
cargo update -p <crate>
```

### Unmaintained / unsound advisories
There is no patch. Either replace the crate with a maintained alternative
(propose one, do not swap silently) or, if the user accepts the risk, add a
scoped ignore in `deny.toml` WITH a justification comment and an expiry note.
Never ignore an advisory globally to make the scan green.

### cargo-deny failures
- **advisories**: same handling as cargo-audit above.
- **bans / sources**: remove the banned or untrusted crate, or justify it
  explicitly in `deny.toml` with a comment.
- **licenses**: NEVER add a license to the allow-list on your own judgement.
  Report it and let the user decide; this is a legal call, not a technical one.

### clippy lints
Fix in code following each lint's guidance (correctness and suspicious first,
then perf, complexity, style). Re-run until clean. Do not silence a lint unless
the finding is a proven false positive, and then scope
`#[allow(clippy::<lint>)]` to the single item with a reason comment. Never add a
crate-level `#![allow(...)]` to hide a real finding.

### Functions over the complexity limit
Refactor each function the complexity gate reported into smaller
single-responsibility functions: extract match arms and nested branches into
named helpers, lift error handling out of the happy path with `?`, and split
functions that do two jobs. NEVER raise the `-C` limit of lizard, and never drop
the gate to make the report green. Re-run `lizard -l rust -C 10 -w` until it
reports nothing.

### Edition suggestions
Apply ONLY when behavior-preserving and the user wants the migration:
```bash
cargo gc fix --edition --workspace          # then bump edition in Cargo.toml
cargo gc fix --edition-idioms --workspace   # optional idiom pass, review each hunk
```
These are optional; skip if they conflict with the project's MSRV. An edition
bump raises the minimum compiler, so confirm the MSRV can move first.

### Prove the fix
The local toolchain rarely equals the declared floor: it may lag (a local scan
flags lints CI never sees) or lead (a clean local scan hides what the floor still
produces). Either way, prove the fix pinned to the **exact floor**, which is what
CI/release build:
```bash
rustup toolchain install <X.Y.Z> --component clippy
cargo "+<X.Y.Z>" gc build --workspace --all-targets --all-features
cargo "+<X.Y.Z>" gc clippy --workspace --all-targets --all-features -- -D warnings
cargo audit && cargo deny check          # both must exit 0
cargo gc test --workspace                 # a security bump must not break behavior
```
Expect `Success No vulnerable packages found`, cargo-deny exit 0, clippy exit 0,
and no remaining edition suggestions you agreed to apply. Keep every helper
toolchain this run downloaded (`rustup toolchain list` shows it): never uninstall
it. It changes no default toolchain, and the next run pinned to the same floor
reuses it. Name the toolchains the run added in the report.
