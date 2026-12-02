# Interop with Perl: what was read (2026-12-02)

For D343 and steps 18c and 29: Acme::Parataxis and Affix, which Stevan
named, read from their repositories by two agents. **[code]** is read in
the source, **[docs]** in a README or the POD only, **[summary]** in a
summary of a page cut short, so unverified. Neither was run.

## Acme::Parataxis (sanko/Acme-Parataxis.pm, v0.1.7)

Read: `README.md`, `lib/Acme/Parataxis.pm` (to about 80,000 of 102,000
characters), `lib/Acme/Parataxis.c` (its first 40,000 and last 60,000
characters), `builder/Acme/Parataxis/Builder.pm`.

- **Stackful cooperative fibers, on one OS thread, in one perl
  interpreter** [code]: each fiber has its own C stack, mapped
  (`FIBER_STACK_SZ` 64 MiB with `MAP_NORESERVE` on Linux, 8 MiB on macOS)
  over a `PROT_NONE` guard; the switch is hand-written assembly on x86-64
  (callee-saved registers, the stack pointer swapped) and AArch64 (FPCR,
  FPSR and d8 to d15 too), `CreateFiber`/`SwitchToFiber` on Windows,
  `ucontext` elsewhere; the header says glibc's `swapcontext` costs a
  `rt_sigprocmask` system call each switch, which is why.
- **perl's state is swapped at each switch** [code for the struct, the
  pads; summary for the swap's body]: per fiber, `PL_curstackinfo`, the
  argument, mark, save and mortal stacks, `PL_curcop`, `PL_op`,
  `top_env`; and every fiber its own pad for each active sub, by setting
  `CvPADLIST` and `CvDEPTH`.
- **Affix's part** [code]: it compiles `Parataxis.c` (which includes
  `perl.h`, built against `$Config{archlibexp}/CORE`) through
  `Affix::Build`, and binds its exported functions; the work on perl's
  internals is that C, not FFI.
- **Its thread pool never runs perl** [code]: "a C-only thread with no
  perl interpreter on it", for sleeping, reading and writing.
- **Its own warnings** [code, docs]: a `longjmp` must not cross fiber
  stacks; a "known limitation" of a recursive sub re-entered (cut off);
  preemption off by default; a tight loop blocks the thread; no
  releases.

## Affix (sanko/Affix.pm, v1.4.3)

Read: `README.md`, `lib/Affix.pm` and its POD.

- A Perl FFI module, FFI::Platypus's niche, over its author's "infix",
  "JIT-compiled trampolines" [docs]; it loads an XS part (`XSLoader`)
  [code], though the README says "without XS" of its user's side.
- Callbacks from C into Perl; from a foreign OS thread it "attempts to
  attach a temporary Perl context", which "should be sufficient" [docs].
- Structs, unions, arrays, strings in UTF-8 and wide, live views of C
  memory, owned and pinned pointers, destructors attached [docs].
- No comparison with FFI::Platypus in its documents.

## What D343 takes from them

Parataxis's technique, swapping one interpreter's stacks, is not for the
bridge, which would depend on perl's internals holding still: there, perl
runs on a thread of its own as an actor. Its stacks behind a guard page
and its switch with no system call are a reference for step 29 if Curly's
own runtime goes stackful. Affix is an alternative to FFI::Platypus to
watch; nothing in it changes D329.
