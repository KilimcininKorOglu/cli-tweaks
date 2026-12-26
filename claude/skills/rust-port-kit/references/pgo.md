# Profile-guided optimization for the ported crate

Profile-guided optimization (PGO) builds the crate twice. The first build records which branches and functions the workload uses. The second build uses that record. PGO helps some programs and not others, so every result is measured.

## Prerequisites

PGO needs `llvm-profdata`, which ships in the `llvm-tools` rustup component:

```bash
rustup component add llvm-tools
```

Older toolchains name the component `llvm-tools-preview`. Find the tool in the active toolchain:

```bash
host=$(rustc -vV | awk '/^host:/ {print $2}')
profdata="$(rustc --print sysroot)/lib/rustlib/$host/bin/llvm-profdata"
"$profdata" --help | head -1
```

These commands were run on a nightly toolchain on an Apple silicon Mac. They were not run on a stable toolchain or on Linux.

## Release profile

```toml
[profile.release]
opt-level = 3
lto = "fat"
codegen-units = 1
```

`panic = "abort"` changes behaviour, because a panic no longer unwinds. Leave it out unless the blueprint accepts that change.

## Steps

Use `cargo gc` only if the check in step 4 of the skill found `cargo-gc`. Otherwise leave out the word `gc`.

1. Build the instrumented binary. Use an absolute path for the profile directory:

   ```bash
   rm -rf "$PWD/pgo-data"
   RUSTFLAGS="-Cprofile-generate=$PWD/pgo-data" cargo gc build --release
   ```

2. Run the instrumented binary on three to five representative inputs. Do not benchmark this binary. It is slower than a normal build.

   ```bash
   for seed in 1 2 3; do ./target/release/sim "$seed" 100000 2000 > /dev/null; done
   ```

3. Merge the raw profiles:

   ```bash
   "$profdata" merge -o "$PWD/pgo-data/merged.profdata" "$PWD/pgo-data"
   ```

4. Build with the merged profile:

   ```bash
   RUSTFLAGS="-Cprofile-use=$PWD/pgo-data/merged.profdata" cargo gc build --release
   cp target/release/sim ../sim_pgo
   ```

5. Build the plain release binary again and copy it next to the first one. A change of `RUSTFLAGS` rebuilds the crate, so copy each binary right after its build:

   ```bash
   RUSTFLAGS="" cargo gc build --release
   cp target/release/sim ../sim_plain
   ```

6. Run the tests and the parity loop on `sim_pgo`, then time both binaries on the same workload, five runs each.

## Keep or discard

Keep the profile-guided binary only when it is faster than the plain release binary in the same measurement and when parity still holds.

On the sample port used to test this skill, the profile-guided binary ran in 0.13 to 0.15 s and the plain release binary ran in 0.08 to 0.10 s on a workload of 100000 particles and 2000 steps. The timer resolution was 0.01 s. The result was a regression, so the plain binary was kept. A different program can give the opposite result.

## Fallback without `llvm-profdata`

When the tool is not available, `RUSTFLAGS="-C target-cpu=native"` is a different optimization. Report it as its own stage, never as profile-guided optimization. A binary built with `target-cpu=native` also runs only on CPUs that have the same features.
