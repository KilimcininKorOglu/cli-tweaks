# Port results: <project name>

Every value below comes from a command that ran. Write "not measured" for anything else.

## Scope

- Ported:
- Left out:

## Checks

| Check                | Command                                                        | Result |
|----------------------|----------------------------------------------------------------|--------|
| Tests                | `cargo test --all-targets`                                     |        |
| Doc tests            | `cargo test --doc`                                             |        |
| Clippy               | `cargo clippy --all-targets -- -D warnings`                    |        |
| `unsafe` in own code | `#![forbid(unsafe_code)]` at the crate roots                   |        |
| Parity               | seeds tested, seeds identical, largest absolute error, epsilon |        |

## Benchmark

Workload: 
Machine and toolchain: 

| Stage     | Runs (seconds) | Peak memory | Parity holds |
|-----------|----------------|-------------|--------------|
| legacy    |                |             |              |
| safe_rust |                |             |              |
| pgo       |                |             |              |

Decision on the profile-guided build (kept or discarded, and why):

## Latent bugs found in the legacy code

| File and line | Problem | Handling in the port |
|---------------|---------|----------------------|

## Not measured

- 
