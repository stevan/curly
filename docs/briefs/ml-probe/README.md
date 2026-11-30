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

## What it would mean for the design

Nothing is decided. If it were taken up: modules first (step 18); then
foreign functions as a step of their own, which erase to FFI::Platypus so
that perl, with FFI::Platypus installed, is their oracle (as the roles perl,
D181, is for roles); a handle to a foreign object freed when it is collected
(as a file handle is, D276); and a Tensor library over the engine that keeps
the data in the engine and checks shapes before each call. The open
questions: FFI::Platypus as a test-time dependency (`DESIGN.md`: "not for
CPAN"), and whether a GPU run checked within a tolerance is an exception to
D2 worth making.
