# Output parity between the legacy binary and the port

Parity means that, for the same input, the Rust binary prints what the legacy binary prints. This file holds the comparison loop and the causes of divergence that were measured on a sample port.

## Comparison loop

Both programs take the same arguments. The loop runs under bash and zsh:

```bash
pass=0; fail=0
for seed in $(seq 1 100); do
  want=$(baseline/legacy_bin "$seed" 1000 500)
  got=$(port/target/release/sim "$seed" 1000 500)
  if [ "$want" = "$got" ]; then
    pass=$((pass+1))
  else
    fail=$((fail+1)); echo "seed $seed: $want vs $got"
  fi
done
echo "pass=$pass fail=$fail"
```

For each differing seed, compute the absolute error between two numbers:

```bash
awk -v a="$want" -v b="$got" 'BEGIN { d = a - b; if (d < 0) d = -d; printf "%.3g\n", d }'
```

## Choosing an epsilon

Exact text equality is the first goal. When it fails for a floating-point program, write down an epsilon and the reason for it, for example "the output is a sum of 1000 values of magnitude 1, so one unit in the last place of the sum is about 1e-13". An epsilon taken from the largest error that happened to occur proves nothing.

## Measured causes of divergence

These cases were measured with a C reference built by `cc` on an Apple silicon Mac and a Rust port.

| Symptom | Cause | Fix |
|---------|-------|-----|
| 6 of 100 seeds differ in the last printed digit, absolute error near 1e-12 | The C compiler fused `x += v * 0.01` into one fused multiply-add. Rust does not fuse. | Build the reference with `-ffp-contract=off`. All 100 seeds then matched exactly. Or accept an epsilon and say so |
| An empty input prints `-0.000000000000` in Rust and `0.000000000000` in C | `Iterator::sum` of an empty `f64` iterator returned `-0.0` on the toolchain used | Seed the sum explicitly: `iter.fold(0.0, \|acc, p\| acc + p)` |

An integration test with the empty input found the second case. The first case needed the 100-seed loop.

## Other sources of divergence to check

- Single precision against double precision in an accumulator.
- The order of a sum or a reduction. Floating-point addition is not associative.
- A random number generator that differs in seeding, in the bit width of the state or in how it converts to a float.
- Hash map iteration order. Rust's default hasher is randomized, so sort keys or use an ordered map when output order matters.
- Integer overflow, which wraps in C for unsigned types and panics in a Rust debug build. Use `wrapping_*` where the legacy code relies on wrapping, and say so in a comment.
- Locale-dependent number formatting in the legacy program.
- Uninitialized memory in the legacy program. The legacy output is then undefined, so record the case as a latent bug and do not copy it.
