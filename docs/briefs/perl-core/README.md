# What perl 5.42's core can teach Curly's runtime about speed

*Kept as written, by a reader who did not build the runtime, asked by
Stevan (2026-11-30). Its `scratchpad/` paths are in this directory
where they were kept ("Files", at the end). Since: T1 is D327; the rest
is not taken up.*

Research report, 2026-11-30. Read only: nothing under `/home/user/curly`
was changed. Every number below was measured in the scratchpad on the
cloud x86 VM (gcc 13, runtime at `-O1`, program at `-O0`, as the driver
builds them), CPU seconds, best of three, against `/opt/perl-5.42/bin/perl`.
The machine was shared with a test run part of the time, so treat a
difference under about 5% as noise.

## The short answer

Most of the gap to perl on the slow benchmarks is not tagged values or
`-O0`. It is a handful of specific costs, and perl's source has a
technique for nearly every one. I prototyped eleven of them in a copy of
the runtime (`scratchpad/variants/`, `scratchpad/repo/`), and with all of
them together, every benchmark's output stayed byte-identical to perl's
and the times went to:

| bench (largest size) | perl | Curly now | with all the prototypes |
|---|---|---|---|
| array 400000 | 0.634 s | 1.436 s (2.26x) | 0.594 s (**0.94x**) |
| io 1200000 | 0.445 s | 1.208 s (2.71x) | 0.606 s (**1.36x**) |
| regex 200000 | 0.305 s | 0.586 s (1.92x) | 0.285 s (**0.93x**) |
| life 400 | 0.535 s | 0.947 s (1.77x) | 0.419 s (**0.78x**) |
| words 120000 | 0.611 s | 0.887 s (1.45x) | 0.621 s (**1.02x**) |
| trees 2000 | 0.353 s | 0.296 s (0.84x) | 0.188 s (0.53x) |
| hash 400000 | 0.811 s | 0.509 s (0.63x) | 0.402 s (0.50x) |

(The `io` and `regex` rows include the n-ary concatenation, which I could
only try by editing the generated C by hand, since it needs the compiler;
see T7.)

The golden suite (3231 tests, gcc, stress knobs on) passed in full against
a scratch copy of the runtime with every prototype the compiler can reach
(all except T7 and T13). Details are under "Validation" at the end.

One finding is a bug of the T791 kind rather than a speedup: **`shift` is
O(n)** (`rt_shift` memmoves the whole array), so a program that drains a
queue is quadratic. Draining a 400,000-element array with `shift` takes
51 seconds in Curly and 0.04 s in perl. perl's fix (an offset into the
allocation) is about 30 lines.

## Ranked list (benefit over cost, best first)

1. **T1. `shift` in O(1)** (av.c `av_shift`): 51 s to 0.017 s on a 400k-queue drain; ~30 lines; no risk to output. A growth bug, not a tuning.
2. **T2. Int-Int fast paths in `+ - * %`, comparisons, `whole_of`** (pp_hot.c `pp_add`): life 0.975 to 0.500 s alone, array -18%, words -13%; ~40 lines; provably the same answers.
3. **T3. Integers to strings by digit pairs, not `snprintf`** (sv.c `uiv_2buf`): array -33%, io -17%; 4-8x faster per conversion (measured); ~30 lines; checked equal to `%PRId64` on 20 million values.
4. **T4. A string sort converts each value once** (pp_sort.c's pre-pass): array -37% alone; ~25 lines; no risk.
5. **T6. The matcher keeps its memory between matches** (regexec.c `PL_regmatch_slab`): regex -21%; ~40 lines; keep D243's accounting as it is.
6. **T8. Freed blocks kept on size-class lists** (sv.c arenas, `more_sv`/`more_bodies`): io -17%, regex -11%, life -11%, words -10%, trees -12%; ~40 lines; touches the collector.
7. **T7. One allocation for an interpolated string** (pp_hot.c `pp_multiconcat`): io -15%, regex -10%; ~30 lines runtime plus a compiler change; only where the pieces have no side effects.
8. **T5. `sort { $a <=> $b }` without running the block** (op.c `S_simplify_sort`): not prototyped; I estimate 15-25% of array (a guess, see the section); ~60 lines plus a compiler pattern.
9. **T13. An anonymous array gets exactly its room** (av.c `av_make`): trees peak 13.2 MB to 10.2 MB (perl 8.5 MB); ~15 lines plus a compiler call.
10. **T9. `readline` with `getdelim`** (sv.c `sv_gets`'s buffer scan): 8% fewer instructions on io, no time difference I could measure; ~20 lines.
11. **T10. ASCII bytes copied in one go** (inline.h `is_utf8_invariant_string_loc`): io -6%; 4 lines.
12. **T11. Skip starts the first class can't take** (regexec.c `find_byclass`): regex -10%, words 0; ~25 lines; **reopens a rejection of D242**, so a proposal first.
13. **T12. ASCII class test without the binary search** (handy.h `PL_charclass`): regex -2%; 5 lines.
14. **T14. Keep each key's hash beside it** (hv.c HEK): not measured; hash is already faster than perl. Last.

Not from perl, but found on the way and worth having: printing an Int to a
file formats it twice (`emit_checked` with `write` 0 calls
`format_number`): 2 lines, io -2%; `push @a, $x` allocates a list for one
value (`rt_array_new` is 11.6% of array once the rest is done); the
`number` struct `numeric` returns is 40 bytes through memory.

---

## T1. `shift` and `unshift` without moving the array

1. **perl.** av.c `Perl_av_shift` (line 948): the array's start moves up by
   one, `AvARRAY(av) = AvARRAY(av) + 1; AvMAX(av)--; AvFILLp(av)--` (lines
   971 to 973); nothing is copied. `Perl_av_unshift` (881) puts new values
   into that gap first (`i = AvARRAY(av) - AvALLOC(av)`), and
   `Perl_av_extend_guts` (96) slides the values back to `AvALLOC` before it
   grows the allocation.
2. **Curly.** rt.c `rt_shift` (1707) does `shift_values(a, 0, 1,
   a->count)`, a memmove of every remaining value; `rt_unshift` (1691)
   memmoves them all up. So `shift` is O(n) and a queue drained with it is
   O(n^2).
   Measured (`scratchpad/q/shiftq.pl`, `my @q = (1..$n); $s += shift @q
   while @q`): 50k 0.47 s, 100k 2.06 s, 200k 10.6 s, 400k **50.9 s**;
   perl 0.005 to 0.037 s. `make bench`'s `array` never shows it because
   its queue stays under 50.
3. **Refcounts?** No. Nearest equivalent is exact: an `rt_array` field
   `front` (values shifted off before `items`), so `items` is perl's
   `AvARRAY` and `items - front` is `AvALLOC`.
4. **Helps.** Any queue: the 400k drain goes from 50.9 s to **0.017 s**.
   `array` at 400k: no change (1.47 vs 1.48 s; its queue is short).
5. **Cost.** About 30 lines (prototype in `variants/apply.py`, `shift`):
   `rt_shift` bumps `items`, `rt_unshift` uses the gap when it is big
   enough, `reserve` slides back before it reallocates, and the two
   `free(a->items)` and `storage()` use the base. No WRONG risk: no value
   or order changes, only where the row starts. The collector marks
   `items[0..count)` as before; the cap accounting counts `room + front`.
   Risk is a missed `free`/`realloc` of `items` elsewhere (I found only
   `reserve`, the sweep and `free_list`), which `make sanitize` would catch.
6. **Reimplement** the idea; no code to port.

## T2. Two Ints: answer at once

1. **perl.** pp_hot.c `pp_add` (1808): "special-case some simple common
   cases" (1823): when both operands are plain IVs it adds them directly
   if the top two bits show no overflow (1828 to 1843), before any of the
   general machinery. The same in pp.c `pp_subtract` (1910, 1926) and
   `pp_multiply` (1319, 1333), and `pp_eq` (pp_hot.c 1669) compares two IVs
   directly.
2. **Curly.** Every arithmetic operator calls `numeric` (rt.c 700) on both
   operands, which builds a 40-byte `number` struct returned through
   memory, then `integral`, `two_answers`, `soft_pair`, `checked`. In the
   `life` profile, `rt_add` called with two Ints costs about 170
   instructions inclusive (161M self + 119M in `numeric` over 1.65M calls);
   `numeric` alone is 21.8% of `life`'s instructions.
3. **Refcounts?** No. The tag is the flag check: `a.tag == RT_TAG_INT &&
   b.tag == RT_TAG_INT`.
4. **Helps.** Measured, this alone: `life` 0.975 to **0.500 s** (-49%),
   `array` -18%, `words` -13%, `io` -7%, `regex` -5%.
5. **Cost.** About 40 lines: a fast path at the top of `rt_add`, `rt_sub`,
   `rt_mul`, `rt_mod`, `compare_numbers` and `whole_of`. **No WRONG risk,
   by reading the general path**: for two `RT_TAG_INT` operands, `numeric`
   sets `is_int` and `plain`, so `integral` is true, `two_answers` cannot
   fault (it needs a non-plain operand), `soft_pair` is 0, and the answer
   is `checked(r, overflow)`: exactly the fast path, overflow fault
   included. `rt_mul`'s overflow with two Ints faults by the
   `x.is_int && y.is_int` branch, the same message. `rt_mod` with two Ints
   is `whole_part` = the Int. The golden run (below) agrees.
   A second fast path for two non-integral Nums (perl's "both args are
   NVs") is possible but must keep D35's rule that whole Nums go the
   integer way; not tried.
6. **Reimplement.** The idea is two lines of perl; nothing to port.

## T3. An integer as a string by two digits at a time

1. **perl.** sv.c `Perl_uiv_2buf` (2816): writes the digits backwards from
   the end of a buffer two at a time from `int2str_table` (2769), a table
   of "00" to "99", reading and writing 16 bits per step. Used by
   `sv_2pv_flags` (3092) and by `do_print` (doio.c 2185 to 2212), which
   prints an IV without making a string at all.
2. **Curly.** rt.c `format_number` (466) is `snprintf(buf, 32, "%" PRId64,
   ...)` for every Int made a string or printed. In the `array` profile,
   `format_number` is **53.9%** of all instructions (824M of 1529M), almost
   all of it `__printf_buffer`, `_itoa_word` and `strchrnul`.
3. **Refcounts?** No; this is the conversion, not the caching (T4 is the
   caching).
4. **Helps.** Microbenchmark (`scratchpad/micro/itoa2.c`, 20M values,
   `-O1`): 5-digit ints, snprintf 41.7 ns vs table 10.5 ns with gcc, 43.7
   vs 5.7 ns with clang; 13-digit ints 58.5 vs 32.0 ns (gcc). Checked equal
   to `snprintf("%" PRId64)` on 20 million random values and on INT64_MIN,
   INT64_MAX, 0 and -1. In the runtime, alone: `array` 1.470 to **0.989 s**
   (-33%), `io` -17%, `regex` -3%.
5. **Cost.** About 30 lines (`variants/apply.py`, `itoa`). WRONG risk is
   low and testable exhaustively at the edges: INT64_MIN (negate as
   unsigned), 0, the 10^k boundaries. Nums stay on `%.15g` (see Rejected).
6. **Reimplement.** The two-digit table is a well-known technique and
   needs no perl text. If perl's `uiv_2buf` were copied instead it would
   join `sort.c` under D82's licence note; there is no reason to.

## T4. A string sort makes each value a string once

1. **perl.** pp_sort.c `pp_sort`: before a built-in sort, one pass over
   the list (870 to 900) calls `sv_2pv_flags` on every value that is not
   already a string (897), which caches the string in the SV (sv.c 3092
   to 3122, `SvPOKp_on`), so the n log n comparisons (`sortsv_cmp`,
   1042) never convert again.
2. **Curly.** sort.c `rt_sort_strings` (405) already makes the pass (for
   its faults), throws the strings away, and then every comparison calls
   `rt_str_cmp` -> `compare_strings` (rt.c 1351) -> `to_str` ->
   `snprintf`. `sort @a` of 50,000 integers made 1,491,502 `snprintf`
   calls; `rt_sort_strings` is **69%** of `array`'s instructions.
3. **Refcounts?** perl's way (cache the PV in the SV) does not transfer:
   a value has no slot for its string (D25). The nearest equivalent is
   exact for this case: keep the strings **beside the sort**, in a
   malloc'd array of `const rt_str *` (strings) and `scratch` structs
   (numbers), indexed by the position the merge hands back. The block-less
   sort calls no program code and allocates nothing on the heap while it
   runs, so no collection can move or free anything (nothing moves anyway,
   D26) and the scratch strings live exactly as long as the sort.
4. **Helps.** Alone: `array` 1.470 to **0.921 s** (-37%); with T3 as well
   the conversions are both fewer and cheaper.
5. **Cost.** About 25 lines (`variants/apply.py`, `sortkeys`): the `ASK`
   macro also records the two positions (`s->ia`, `s->ib`), and
   `rt_sort_strings` compares the cached keys with the same
   `memcmp`-then-length rule as `compare_strings`. No WRONG risk: the same
   merge, the same comparisons in the same order, the same bytes compared.
   Faults still come from the first pass, in list order, as now. Nothing
   for the collector. (The same keys could also serve `sort { $a cmp $b }`
   once T5 recognises it.)
6. **Reimplement.** It is a change to Curly's own port's driver, not more
   perl code; `sort.c` keeps its D82 note as it is.

## T5. `sort { $a <=> $b }` without the block (not prototyped)

1. **perl.** op.c `S_simplify_sort` (14290) recognises `{ $a <=> $b }`,
   `{ $b <=> $a }`, `{ $a cmp $b }`, `{ $b cmp $a }` and drops the block,
   setting `OPpSORT_NUMERIC` (14380) and `OPpSORT_DESCEND`. `pp_sort` then
   numifies every value once, in list order (pp_sort.c 884 to 893), and
   sorts with a C comparator: `S_sv_i_ncmp` (1327) when every value is an
   IV, else `S_sv_ncmp` (1304), which is `do_ncmp`, the same function
   `<=>` itself uses; `OPpSORT_REVERSE` (1050) reverses in place.
2. **Curly.** The block runs through the resumable merge of D83 for every
   comparison: `rt_sort_next` (sort.c 140) returns, the generated C calls
   `rt_num_cmp`, then `rt_sort_answer` (65) runs `whole_of` on the answer.
   With T2 to T4 in, `rt_sort_next` is still 32% of `array` (both sorts),
   `rt_num_cmp` 7%, `rt_sort_answer` 6.6%.
3. **Refcounts?** No. perl caches the NV in each SV; Curly's values are
   already numbers or are converted per comparison as now (a key array of
   `number`s would be the T4 equivalent for strings in a numeric sort).
4. **Helps.** `array`'s first sort. **A guess**: the machine's state in a
   struct (every variable a load and a store) against the same merge with
   locals in registers, plus no `rt_num_cmp`/`rt_sort_answer` calls, I
   would expect 15-25% off `array` after T2-T4. Not measured.
5. **Cost.** About 60 lines: a non-resumable copy of the merge in the
   runtime (or the existing machine driven by a C loop, which is simpler
   and keeps one copy of perl's order), plus the compiler's recognition of
   the four blocks. **WRONG risk, and a decision to make**: the order of
   comparisons is invisible only because `<=>` on two numbers has no
   effect; the faults are not. Today a list `(1, "x", undef)` faults on
   whichever bad value the merge compares first; perl's pre-pass meets
   them in list order (it warns `isn't numeric` for "x" first). A pre-pass
   in list order is perl's own order and is the better rule, but it moves
   which fault message a program gets, so it wants a line in DECISIONS.
   The answer itself cannot change: `S_sv_ncmp` is `do_ncmp`, which is
   what Curly's `compare_numbers` already reproduces, and T173 (the 32-bit
   cut) cannot arise since `<=>` gives -1, 0 or 1.
6. **Reimplement**, and keep the merge in `sort.c` (already a port, D82).

## T6. The matcher keeps its memory from one match to the next

1. **perl.** regexec.c `Perl_regexec_flags` (3686): the backtracking state
   lives in `PL_regmatch_slab`, allocated on the first match ever
   (3893 to 3897) and kept; `S_push_slab` (4495) reuses a next slab if one
   was made before. A match allocates nothing in the common case; the
   capture offsets live in the regexp itself.
2. **Curly.** regex.c `re_begin` (650) mallocs the captures, `re_push`
   (375) reallocs a stack from 0 to 192 words on the first SPLIT or SAVE,
   `re_remember` (445) callocs the memory of D240, `rt_match_list` (720)
   reallocs `found`, and `re_free` (340) frees all four. That is three or
   four malloc/free pairs per match; in the `regex` profile malloc, free
   and `malloc_consolidate` are 24% of instructions.
3. **Refcounts?** No. Nearest equivalent: four buffers in `rt_ctx`, grown
   but never freed until `release`. No matcher runs inside another (no
   code in patterns; `re_piece`'s allocations can collect, and a
   collection runs no match), so one set per context is enough, and D28 is
   kept (it is the context's, not global).
4. **Helps.** Alone: `regex` 0.612 to **0.485 s** (-21%); `words` (one
   match per line) no measurable change.
5. **Cost.** About 40 lines (`variants/apply.py`, `rebuf`). **Keep D243
   exactly**: the prototype counts against the cap what the match would
   have allocated (the same `re_count` calls, the same virtual `room`),
   not what the context holds, so a program under `CURLY_HEAP_CAP` faults
   where it did. `tried` must be zeroed for the bytes used (`memset` where
   `calloc` was), which costs what calloc's zeroing cost. No effect on
   D240's memo or D244's limit. The collector does not see these buffers
   (it never did). `release` should free them for `make sanitize`.
6. **Reimplement.** Nothing of regexec.c's text is needed.

## T7. One allocation for an interpolated string

1. **perl.** pp_hot.c `pp_multiconcat` (682, described from 600): since
   5.28 the peephole optimiser (peep.c `S_maybe_multiconcat`, 200) turns
   `"line $i of $n: "` and chains of `.` into one op that gets every
   argument's string, sums the lengths, grows the target once and copies
   each piece in.
2. **Curly.** The compiler makes a chain: `"line $i of $n: "` is four
   `rt_concat` calls (`bench/io.pl` line 11 in the generated C), each a
   `str_new` and a copy of everything so far; `regex.pl`'s line is seven.
   In the io profile with T2 to T4 done, `rt_concat` is 33% inclusive.
3. **Refcounts?** perl writes into its TARG (a pad SV reused across
   iterations, which relies on it being unshared). That part does not
   transfer; the one-allocation part does, exactly: `rt_concat_n(cx, n,
   values)` converts each piece (numbers into `scratch`es on the C stack),
   sums `len` and `chars`, calls `str_new` once, then `alive()` and copies
   each, which is `rt_concat`'s own rule for the collector.
4. **Helps.** Measured by editing the generated C by hand
   (`variants/io_cat.c`, `regex_cat.c`): `io` 1.260 to **1.077 s** (-15%),
   `regex` 0.603 to **0.544 s** (-10%).
5. **Cost.** About 30 lines of runtime plus the compiler emitting it.
   **WRONG risk, and the rule that removes it**: a chain converts (and can
   fault on) each piece as it goes; one call converts after every piece is
   computed. I checked perl's order: `my $s = "x$u" . f();` warns about
   `$u` *before* `f` is called, because `"x$u"` is its own multiconcat
   (`perl -MO=Concise` shows two). So the safe rule is perl's boundary:
   merge the pieces of one interpolated string, or a chain whose operands
   are constants and variables; never merge across a call or anything with
   an effect. Under that rule the order of faults is the chain's. A
   program under `CURLY_HEAP_CAP` allocates less, so it may not fault
   where it did; that removes a fault, never adds a different output.
6. **Reimplement.** The idea is small; perl's implementation is tied to
   its op tree and SV flags.

## T8. Freed blocks kept on lists by size

1. **perl.** sv.c: SV heads come from arenas (`Perl_more_sv`, 273) and SV
   bodies from per-type arenas (`Perl_more_bodies`, 859, described at
   815); a freed head or body goes on a free list (`PL_sv_root`,
   `PL_body_roots`) and the next `new_SV` pops it, with no call to malloc.
2. **Curly.** rt.c `block_new` (327) is a `malloc` for every string, array
   and reference; the sweep in `rt_collect` (205) `free`s every dead block.
   malloc/free are ~13% of `io`, ~11% of `life`, ~20% of `words`.
3. **Refcounts?** No; perl's free lists are filled by refcount drops, here
   by the sweep, which already visits every dead block. The nearest
   equivalent: 16 lists in `rt_ctx` for blocks of 16 to 256 bytes,
   rounded up to 16; `block_new` pops one before it mallocs; the sweep
   pushes a dead small block instead of freeing it. Under
   `CURLY_GC_POISON` nothing changes (dead blocks are kept, as now). The
   block's class goes in `marked` bits 8 to 12 (so `rt_array_new` must OR
   in `IS_ARRAY`, not assign it). D322's rule holds: memory is handed out
   again only after a collection, which bumps `generation`.
4. **Helps.** Alone (`variants/alloc_patch.py`): `io` -17% (1.290 to
   1.070), `regex` -11%, `life` -11%, `words` -10%, `trees` -12%, `array`
   -8%.
5. **Cost.** About 40 lines. No effect on any value printed. Effects to
   decide: memory on the lists is not returned to the system (perl's
   arenas never are either), and is not counted in `held` (it is free);
   so the cap (D65) still counts what is live, but peak RSS can stay at its
   high-water mark. Carving blocks from 64 KB chunks instead of malloc'ing
   each would also save malloc's 16-byte header per block (a memory win
   for `trees`), at more lines; not tried.
6. **Reimplement.**

## T9. `readline` straight out of the stream's buffer

1. **perl.** sv.c `Perl_sv_gets` (8834): when the handle allows it
   (`PerlIO_fast_gets`, 8957) it scans the read-ahead buffer with `memchr`
   for the separator and copies the whole run at once (9079 to 9101), the
   "breathtakingly efficient cheating" (8981).
2. **Curly.** io.c `read_line` (66) calls `getc` once per byte (5% of
   `io`'s instructions in getc, 4% in `read_line`).
3. **Refcounts?** No. The C library has perl's technique as `getdelim`
   (POSIX 2008, on glibc and macOS): it `memchr`s the FILE's own buffer and
   grows a caller's malloc'd buffer, which is `cx->read_buf`/`read_room`
   already.
4. **Helps.** `io` instructions 1038M to 957M (-8%), but no time difference
   I could measure (1.263 vs 1.260 s): glibc's single-threaded `getc` is a
   few cheap, well-predicted instructions per byte. Small.
5. **Cost.** About 20 lines (`variants/apply.py`, `readline`). Care: an end
   met after a last line with no newline must set `*ended` and reset
   `perl_errno` as now (the prototype does it when the line does not end
   in `\n`); `at_end`'s `getc`/`ungetc` still works on the same FILE.
6. **Reimplement**, by calling libc.

## T10. Bytes that are all ASCII copied in one go

1. **perl.** inline.h `Perl_is_utf8_invariant_string_loc` (1406) and
   `S_variant_under_utf8_count` (1954) test a word at a time for a byte
   past ASCII; most strings then need no conversion.
2. **Curly.** io.c `bytes_as_characters` (13) counts high bytes, then
   copies byte by byte with a branch each (3.7% of `io`).
3. **Refcounts?** No.
4. **Helps.** Just the `memcpy` when the count is 0: `io` -6%. The
   word-at-a-time count would add a little more.
5. **Cost.** 4 lines. No risk.
6. **Reimplement.**

## T11. A start the first class can't take is not tried

1. **perl.** regexec.c: `regstclass` (the start class `study_chunk`,
   regcomp_study.c 1474, finds) is used by `S_find_byclass` (2273) to skip
   to the next position whose character could begin a match before
   `regtry` (4167 to 4186).
2. **Curly.** D242 skips starts for a program that begins with `^` or a
   character, by looking at `code[2]` only after `SAVE 0`. `/([a-z]+)/g`
   begins `SAVE 0, SAVE 2, CLASS`, so every byte of the line is a full
   `re_try` (reset captures, two pushes, a failing class, pops).
3. **Refcounts?** No.
4. **Helps.** Prototype: past the leading SAVEs, if the first instruction
   is a CLASS, advance `at` until `re_class` takes the character. `regex`
   0.600 to **0.537 s** (-10%); `words` no change (its lines are mostly
   letters).
5. **Cost.** About 25 lines; no analysis, one look at the first
   instruction after the SAVEs, so it skips only a start whose first step
   would fail, D242's own test, and it cannot interact with D240's memo
   (a skipped start sets no bit). **But D242 lists "a set of first
   characters for a class" under Rejected**, so this reopens a decision
   and needs a proposal that says so. The same look past leading SAVEs
   would also let D242's character skip fire for `/(x...)/`, which today it
   does not.
6. **Reimplement.**

## T12. A class test on an ASCII character without the binary search

1. **perl.** handy.h `PL_charclass` (1604): one table lookup per ASCII
   character for `\w`, `\d`, `\s` and the rest (1619 to 1629).
2. **Curly.** regex.c `re_in` (301) binary-searches the Unicode range table
   for every character (4.5% of `regex`).
3. **Refcounts?** No.
4. **Helps.** Prototype (scan the table's first ranges while they start at
   or below the character): `regex` -2%, `words` -3%. Within noise.
5. **Cost.** 5 lines; correct for any sorted range table.
6. **Reimplement.** Not worth a 128-entry table unless the profile moves.

## T13. An anonymous array gets exactly its room

1. **perl.** pp.c `pp_anonlist` (6061) calls av.c `Perl_av_make` (466),
   which allocates exactly `size` slots; `av_extend_guts` grows by a fifth
   (`key + maxp/5`) rather than doubling.
2. **Curly.** `[make(...), make(...)]` is `rt_array_new` then two
   `rt_list_add`s, and `reserve` (rt.c 1466) rounds the first allocation
   up to 8 values (128 bytes) for a two-value node.
3. **Refcounts?** No.
4. **Helps.** Prototype (a `rt_reserve_exact(cx, list, 2)` after the
   `rt_array_new` in the generated `trees` C): peak RSS **13.2 MB to 10.2
   MB** at 2000 (perl 8.5 MB, of which 5.4 MB is perl's own start-up);
   time within noise. Changing `reserve`'s first room alone did nothing:
   the list is built one value at a time, so the count must come from the
   compiler.
5. **Cost.** About 15 lines and a compiler call where a list's length is
   known. No risk to output. The rest of the memory gap is the collector's
   headroom (the heap about doubles between collections, D66), which is
   inherent to D26, and the 64-byte `rt_array` header, whose last three
   fields only a hash uses.
6. **Reimplement.**

## T14. Keep each key's hash beside it (not measured)

1. **perl.** hv.c `Perl_hv_common` (485): each entry's HEK carries its
   hash, so a probe compares hashes before bytes, and `S_hsplit` (1661)
   moves entries without rehashing a key.
2. **Curly.** hash.c `hash_find` compares bytes for every occupied slot it
   probes, and `index_add` rehashes every key when the index is rebuilt.
3. **Refcounts?** perl's shared key table (`PL_strtab`) is refcounted and
   does not transfer; the per-entry hash does: store some bits of the hash
   in the index word beside the pair number.
4. **Helps.** `hash` is already 0.6-0.7x of perl; a guess of a few percent.
   It would cost index memory, and `hash` already uses more than perl.
5. **Cost.** ~30 lines. Last on the list.
6. **Reimplement.**

---

## Looked at and rejected

- **Copy-on-write (`PERL_ANY_COW`, `sv_setsv_flags`, sv.c 4218), stealing
  a TEMP's buffer, and modify-in-place when `SvREFCNT == 1`.** All three
  exist to avoid copying a mutable buffer that might be shared; they read
  the refcount to know it is not. Curly's strings are immutable (D24), so
  sharing is already free and needs no copy-on-write; and there is no
  refcount to prove a string unshared, so modifying in place has no safe
  trigger. The nearest thing, D326's buffer with room for `.=`, is already
  built. Does not transfer.
- **TARG and PADTMP reuse** (every op writes its result into a pad SV kept
  from one run to the next; `chomp` works in place, pp.c `S_do_chomp`
  759; `substr` writes into TARG). This is why perl's `io` loop allocates
  nothing per line and Curly's allocates for `readline`, `chomp`,
  `substr` and each concatenation. Under D24 + D26 a result must be a new
  string unless the compiler can prove the old one is unreachable (escape
  analysis), which is a large project. What can be had is T7 (fewer
  results) and T8 (cheaper allocation). **This, with the collector's
  headroom, is most of what is left of `io`'s 1.36x.**
- **Caching a conversion in the value** (`SvPOKp` beside `SvIOK`, sv.c 3092
  to 3122). Values are two immutable words (D25); there is no slot. T4 is
  the equivalent where it matters (a sort), and T3 makes the conversion
  itself cheap enough that caching matters less elsewhere.
- **`SvGROW`, `sv_grow` (sv.c 1368) and `PERL_STRLEN_ROUNDUP`.** Rounding a
  mutable buffer up leaves room to grow; an immutable string never grows,
  so `str_new`'s exact size is right, and the one case that grows (`.=`)
  has D326.
- **Formatting a Num** (`SNPRINTF_G`, sv.c 44 to 48 and 3153): perl calls
  the C library's `%g` too, so Curly's `snprintf("%.15g")` is already
  perl's way. A shortest-round-trip algorithm (Ryu and the like) prints
  different digits from `%.15g`; any replacement would have to reproduce
  `%.15g` exactly, which is a project with a real WRONG risk for a cost
  that did not show in any profile.
- **`grok_number_flags` (numeric.c 1067) and `my_atof3` (1673).** perl reads
  a decimal with the C library's `strtod` (`Perl_strtod` is defined in this
  build, numeric.c 29 to 121), as Curly does; Curly's integer path is
  already one pass. Nothing to borrow. (`from_string` copies the text
  before `strtod` because of D326's slices; that copy is not in any
  profile.)
- **`re_intuit_start` (regexec.c 937): a required substring, a least
  length, anchored or floating, found with `fbm_instr` (util.c 1100).** D240
  rejected it on purpose: the analysis must be exactly right for every
  construct and T570 is a place where perl 5.42 itself gets it wrong. The
  failing match in `bench/regex.pl` (`/zzz\d/`) is already a `memchr` that
  finds no `z` (D242). Not worth reopening on this evidence.
- **perl's hash function and seeded order** (`hv_func.h`, SipHash-1-3 or
  Zaphod32). Slower than FNV-1a for short keys, and the order is
  insertion order by D27. Nothing to gain.
- **The shared string table `PL_strtab`.** Refcounted; under a tracing
  collector it would be a weak interning table the collector must clear.
  Machinery for a benchmark Curly already wins.
- **PerlIO's layers** (`PerlIO_write`, perlio.c). Equivalent to stdio's
  `fwrite` buffering, which Curly uses. `fwrite_unlocked` might shave a
  little; not perl's idea.
- **perl's merge sort itself.** Already ported (D82). The cost that is
  left in the sort is D83's resumable machine, not the algorithm; T5
  removes it where the block is one of perl's four.

## What perl's source cannot help with

- **`-O0` for the program's C.** `curly_main` self time is 2-7% of the
  profiles: the generated code is a run of calls, and the runtime, at
  `-O1`, is where the time goes. Not a lever.
- **Tags checked by every operator (D25, D28).** After T2 a fast path is a
  compare of two tags and an add: the check is two instructions, not the
  cost. What costs is the general path's 40-byte `number` struct, which
  is Curly's own (shrinking it would help every Num operation).
- **Immutable strings and no refcounts (D24, D26)**: see TARG above. With
  every technique here, `io` stays at about 1.36x for that reason.
- **Memory**: the collector keeps about twice the live heap between
  collections (D66); perl frees at the last reference. T13 and splitting
  `rt_array` narrow it; the rest is the design.

## Licence

Nothing proposed here needs perl's text. Each item is an idea reimplemented
in Curly's own code (the digit-pair table, the array offset, the free
lists, the matcher's kept buffers, the n-ary concatenation, the
start-class skip are all standard techniques). `sort.c` stays the one
port, under D82's note; T4 and T5 change only how Curly drives it. If
anyone chose to copy `uiv_2buf` or `sv_gets` verbatim instead, that code
would be GPL-1+/Artistic like `pp_sort.c`, belong in a file of its own
with the same note, and be a second thing for D82's licence decision to
cover; there is no need to.

## Validation

- Every prototype's output was compared with perl's (md5 of stdout) at the
  sizes timed: all identical.
- The golden suite, `t/run.sh` in a scratch copy of the repository (gcc,
  `t/knobs.sh`'s stress and poison knobs, `JOBS=3`), run twice: with
  T1-T4, T6, T9, T10, T12 and the double-format fix, **3231 tests, 0
  failed** (`golden-x.log`); with all of those plus T8 (the free lists) and
  T11 (the start class), **3231 tests, 0 failed** (`golden-every.log`).
  T7 and T13 were not in either run, because the compiler does not emit
  their calls. To check that the harness can fail: a formatter with its
  digit pairs swapped, run on twelve tests (`repo-broken/`), gave **12
  tests, 12 failed**.
- Not done: `make sanitize`, clang golden runs, the unit tests, `make
  checks`. The prototypes are evidence for a ranking, not patches.

## Files

Written in a session's scratchpad (2026-11-30); what is kept here is
what makes the rest. The copies of the runtime (`rt_every/`, `rt_stc/`,
`rt_cat/`, `rt_exact/`, `repo/`), the binaries and the callgrind
profiles were not kept: `apply.py` writes the copies again from a
`runtime/` of the commit the report was written at (75c3a54a).

- `apply.py`: each technique as a named, asserted patch to a copy of
  `runtime/` (`shift`, `itoa`, `sortkeys`, `intfast`, `emitint`,
  `readline`, `ascii`, `rebuf`, `reclass`):
  `python3 apply.py runtime/ OUT/ shift,itoa`. `alloc_patch.py`: T8.
- `io_cat.c`, `regex_cat.c`: T7, generated C edited by hand.
- `trees_exact.c`: T13, the same.
- `itoa.c`, `itoa2.c`: `snprintf` against two digits at a time.
- `shiftq.pl`: the quadratic `shift` (T792, fixed since by D327).
- `cpu.py`, `rss.py`: the measuring scripts.
