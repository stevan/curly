# The ML probe: can perl stay the oracle for code that calls an ML engine?

Stevan asked (2026-11-30) for machine learning in the language without
reinventing its wheels. The idea under test: the language calls an existing
tensor engine through foreign functions; written for perl, the same calls go
through FFI::Platypus; perl and the language then run the same compiled
engine, on the same inputs, in the same order, and print the same bits, so
that perl stays the oracle (D2) though neither does the arithmetic. The
language has no foreign functions yet, so `probe.c`, plain C, stands for
what its runtime would do; `probe.pl` is perl's side.

Not a decision and not a step: evidence for one.

## What was run

- perl 5.42.0 (`/opt/perl-5.42`), with **FFI::Platypus 2.12** installed by
  cpanm into a directory of its own (the oracle's library is untouched); its
  own test suite passed under 5.42. It uses the system's libffi (3.4.6).
- **ggml 1.1.1**, commit `bb877c0c51f38c52ee2d5e41d58e3d0c20f3fed4`
  (2026-11-26), `github.com/ggml-org/ggml`, built for the CPU as shared
  libraries with cmake's defaults; gcc 13.3 on the cloud machine (Intel Xeon,
  4 cores).
- `probe.c` and `probe.pl`, the same ggml calls in the same order: a matrix
  multiply (64 by 32 times 32 by 16, from an integer formula, so both sides
  store the same floats); then a network of 2, 4 and 2 trained on XOR, a
  batch of the four cases, cross-entropy, ggml's own gradients
  (`ggml_build_backward_expand`) and its own SGD step (`ggml_opt_step_sgd`),
  500 epochs; each printing the product's floats and the final weights and
  logits as hex, and the loss every 100 epochs to 9 digits.
- `run.sh WORK` does all of it from nothing in about a minute and a half:
  cpanm from cpan.org (`cpanmin.us` is refused by the machine's proxy),
  FFI::Platypus, ggml at the pinned commit, the probe at 1 and 4 threads.

## What it found

1. **Byte-identical.** perl through FFI::Platypus and C print the same 9
   lines: 1,024 floats of the product, 5 losses, 24 weights and logits, every
   bit. At 1, 2, 3 and 4 threads, each side against the other.
2. **The comparison can fail**: one input float on perl's side moved by one
   unit in the last place, and 6 of the 9 lines differ.
3. **The match is the shared engine's, not the numbers'**: ggml's product
   differs from perl's own in-order sum (each rounded to a float) in 668 of
   its 1,024 elements. Done in perl, the arithmetic would not agree; done in
   the engine, on both sides, it does.
4. **Deterministic, but by thread count**: the same count gives the same bits
   on every run; 1 thread gives other losses than 2, 3 or 4 (the loss's sum
   is split among the threads; the product, the weights and the logits are
   the same). So a test pins the count, on both sides.
5. **The boundary is cheap**: about 80 to 150 ns a foreign call from perl
   (66 to 96 ns for a call of a perl sub; two runs). The XOR training, 20,000
   epochs: 0.039 seconds in C, 0.073 under perl, of which 0.024 is perl's
   start with FFI::Platypus. Next to `bench/grey-xor.pl`, pure Perl,
   about 2.5 microseconds an update against about 230 (not the same
   training: grey-xor updates once a sample, the probe once a batch of four).
6. **The engine's errors are not catchable**: a product of mismatched shapes
   fails a `GGML_ASSERT` and ggml calls `abort()`: the process ends with
   status 134, and perl's `eval` sees nothing. A binding has to check every
   shape itself, on the Perl side, before it calls, so that perl dies and
   the language faults by the same rule.

## What it does not show

- **The language's side.** C stands for it. A foreign call in the language
  would have to pass floats, pointers and a struct by value exactly as C
  does; that is the step's work, and it is not done.
- **GPUs.** There is none on this machine. A GPU backend's sums need not be
  in the same order from one run to the next, and the shared engine does not
  help there; tests would pin the CPU backend, and a GPU run be checked
  against it within a tolerance, if at all. Metal (the Mac) and CUDA are
  untried.
- **Scale and the higher API**: no model larger than XOR, and not
  `ggml-opt`'s training loop, only the graph's ops; nothing of memory over a
  long run, or of freeing contexts as values are collected.
- **The other engines** (ONNX Runtime, XLA's PJRT, MLX): not tried.

## Decided (D329)

Stevan, 2026-11-30: FFI::Platypus as a dependency of the tests is fine;
runs on a GPU are left unchecked; and this is taken further only once
modules (step 18) are done, as step 18b, foreign functions, which is for
any C library and not only ML. `PLAN.md` has the step; `SURFACE.md` its
row, Later.

## Running it

    docs/briefs/ml-probe/run.sh /some/scratch/dir

prints `1 thread(s): perl and C byte-identical`, the same for 4, and the
cost of a call, and exits 0; it exits 1 on the first thread count where
the two differ (made to, with the learning rate changed on perl's side).
A second run reuses what the first built. It runs on Linux; it is written
for macOS too (`.dylib`, and ggml's Metal and Accelerate turned off, so
that only the CPU backend is built, as here), but has not been run there.

| File | |
|---|---|
| `run.sh` | everything, from nothing: cpanm, FFI::Platypus, ggml, the probe |
| `probe.c` | the C side, standing for the language: `probe THREADS EPOCHS` |
| `probe.pl` | perl's side, the same calls: `perl probe.pl LIBDIR THREADS EPOCHS` |
| `calls.pl` | a foreign call's cost against a perl sub's: `perl calls.pl LIBDIR` |
| `badshape.pl` | mismatched shapes: ggml aborts, status 134, past `eval` |

## Picking this up

After step 18 is built, before step 18b is proposed:

1. **Run it again.** ggml moves fast (version 1.1.1 was four days old
   when the probe was run), and its API may have moved since; try the pinned commit first, then the newest,
   and say which the step is written against. Check FFI::Platypus's
   version against perl's.
2. **Run it on the Mac**, which has never been tried, and with clang.
3. **Write the language's side for real**, in place of `probe.c`: the
   smallest foreign call the runtime could make, by hand in C beside the
   runtime, holding the same bits. That is the step's first test.
4. **What the step has to decide** (D329 lists them): how a declaration is
   written and erases to FFI::Platypus (its `attach`, and `record` for a
   struct by value, as `probe.pl` does); which types cross; how a foreign
   object is freed when the collector finds it dead (as a file is, D276);
   how a library is found (`.so` and `.dylib`, a path, an environment
   variable); callbacks, or not; and the checks on the language's side
   that keep the engine from aborting (`badshape.pl`).
5. **The tests**: an oracle perl with FFI::Platypus installed, named as
   `CURLY_PERL_ROLES` names the roles perl; the CPU backend and the thread
   count pinned on both sides; a GPU never compared.
6. **The first users**: a Tensor library over ggml, shaped like
   grey-static's Tensor so that `bench/grey/xor.pl` and `mlp.pl` port to
   it, held to perl exactly and to the pure-Perl version within a
   tolerance as a check on the binding; and something that is not ML (a
   database, compression, hashing), to keep the step general.
