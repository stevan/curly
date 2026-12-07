# Review of step 8b's proposal

A reader who did not write it (Fable 5.2, 2026-12-07), given the
proposal in `docs/PLAN.md`, its prototype (`briefs/step8b/`) and perl
5.42.0, on x86-64 Linux with gcc 13 and clang 18, each program run under
`ulimit -s 8176`. Every output below is pasted from a run. The probes
are in `probes/`; the prototype was applied to copies of the tree
(`build/p8b`, and `build/p8c` and `build/p8d` for the two alternatives
tried), never to the tree.

**In short.** The mend does what it says for the programs that die by a
signal today: they fault. But two of its claims are false, and the
programs that show it show a larger problem than T1002 recorded. Under
clang a sub's C frame is some 80 bytes for each statement of arithmetic,
so the count of 1 KB a call is off by ten or twenty times for an
ordinary long sub, not by a little at the edge. With the mend as
proposed, such a sub may recurse a few hundred deep under clang, where
it may recurse thousands deep under gcc and where it runs today.
Measuring against the count's 4 MB is what does that. Two alternatives
were tried and both keep those programs running; one of them makes the
depth the same under both compilers.

## 1. A program that runs today faults with the mend (the proposal: "Every other program does what it does today, at the same depth")

`probes/long800.pl` is a sub of 250 statements of arithmetic that
recurses to a depth it is given and returns; `l250.pl`, `l350.pl` and
`l450.pl` are the same to 250, 350 and 450. perl prints 251, 351, 451.

    depth   gcc today   gcc 8b   clang today      clang 8b
    150     151         151      151              151
    250     251         251      251              fault: recursion too deep
    350     351         351      351              fault: recursion too deep
    450     451         451      exit 139         fault: recursion too deep
    800     801         801      exit 139         fault: recursion too deep
    2400    2401        2401     exit 139         fault: recursion too deep

So at 250 and 350, under clang, the program prints what perl prints
today and faults with the mend. The sub's frame under clang is about
20 KB (8 MB runs out near depth 400), against 1,120 bytes counted. The
measure faults when the stack passes 4 MB, which is half of what is
there: every program whose frames lie between 4 MB and 8 MB of stack
runs today and would not.

It also shows that **T1002 understates the bug as it is today**. It is
not only a sub that "recurses to the limit": a recursion of 450, bounded
and far inside what `LANGUAGE.md` promises ("about 3,700 calls deep for
a small sub and fewer for a large one"), dies by SIGSEGV under clang
today.

## 2. `make sanitize` goes red (the proposal: "`deep.c` and `t/944` as they are: the count still reaches them first. `make sanitize` ...")

`t/944`, on the prototype, with `make sanitize`'s compiler (`clang
-fsanitize=undefined,address -fno-sanitize-recover=all`):

    -3742
     fault: recursion too deep at t/944-fault-one-call-too-deep.pl line 12.

ASan's red zones make the frame of `depth`, a sub of one statement,
0x3c0 bytes and its saved registers, just over the 1,120 it is counted
for. So the measure runs out a few frames before the count, `depth
(3742)` faults, and the test fails. Under gcc and clang without the
sanitizers all four tests that reach the limit pass (`t/944`, `t/3081`,
`t/3475`, `t/4068`), as the proposal says. The proposal ran the
52-statement sub under ASan, and not the suite.

"A frame no larger than its count reaches the count first" is true;
what is not true is that a small sub's frame is no larger than its
count under every build the project tests with.

## 3. What a program does now turns on the C compiler, for ordinary programs

The proposal says a program "whose frames do not [fit] faults where the
stack says", and gives how many: 533 of 7,572 subs under clang. Finding
1's table is what that means for a program: `l250.pl` prints `251`
built with gcc and faults built with clang. A golden test like it would
pass `make golden` and fail `make golden-clang`, with nothing wrong in
either. And step 22e makes every frame larger. The depth a program may
reach under clang, with the mend, is 4 MB over the frame the C compiler
happened to make: about 200 for this sub, about 1,000 for a sub of 50
such statements.

This is the cost of Q1's (a) that the proposal does not weigh: it keeps
the count "and with it the depth that does not move between compilers",
but only for subs short enough, and under clang at `-O0` that is not
many statements.

## Two alternatives, tried

Both are a few lines on the prototype. Neither was run on a Mac.

**The measure against the stack that is there, not against the count's
number** (`measure-7mb.diff`: the prototype's check against 7 MB of the
8,176 KB). The count stays the language's limit; the measure only stops
a program about to run off the stack.

    depth   clang, measured against 7 MB
    250     251
    350     351
    450     fault: recursion too deep
    750     fault: recursion too deep

`t/944` and the other three pass under the sanitizers. Programs that
run today go on running, and the ones that die today fault. What is
left is finding 3, a little further out: the depth still turns on the
compiler. And it leaves about 1 MB below the measure for the deepest
frame and what it calls, less whatever the environment and arguments
take above `rt_run` (Linux lets them have a quarter of the stack's
limit), where the proposal's 4 MB leaves four.

**The body run on a stack of the runtime's own** (`own-stack.diff`:
`rt_run` starts a thread with a stack of 512 MB, which the system
gives as it is touched, and runs the body there). This is Q1's (d),
which the proposal turns down in two sentences.

    depth    gcc     clang
    250      251     251
    350      351     351
    450      451     451
    750      751     751
    5000     fault: recursion too deep     fault: recursion too deep

The count is reached first under both compilers, so a program does the
same under both, to the same depth, until a frame is more than 512 MB
over the count's 3,700 or so: 138 KB a frame, seven times this sub's.
`t/944` and the other three pass under gcc, clang and the sanitizers.
The whole golden suite on it, 4,457 tests: 0 failed under gcc and
under clang.

The proposal's two objections to (d). "D68 turned it down for step 29
to choose": D68's words are Stevan's, that he would "like to avoid
being too tied to the C-stack" and not be boxed in; a stack the runtime
makes is the runtime's to place, which is nearer that than the
process's own. "A larger stack only moves the line: the count would
still not bound a frame": true, and the measure of (a) beside it is
what bounds it. The two together are sound and the same under every
compiler; (a) alone is sound and not the same.

What (d) costs, and was not looked into here: a thread (the first the
runtime has; `exit` and a fault from it end the process as before, and
the suite is the evidence); 512 MB of address space, not memory, which
a limit on address space (`ulimit -v`) would refuse; how ASan and macOS
treat a thread's stack of that size.

## Smaller things

- **The limit's message for what is not recursion.** With a measure,
  a chain of calls that is not recursive, through functions with large
  frames, faults `recursion too deep`. It would take ten functions of
  the tree's largest frame (411 KB) open at once; no program has that.
- **The environment is above `stack_top`.** What the measure leaves
  below it is the stack less 4 MB *less the environment and the
  arguments*, which may be 2 MB. The same is true of the count today.
  Worth a sentence where the proposal says "D68's half of the stack".
- **Q3** is as the proposal says: a single frame larger than what is
  left is not caught, and none is near.

## What held

- **Every generated function opens a frame.** `examples/grey-matrix.pl`
  compiles to 292 functions, and each calls `rt_enter`; `main` is the
  only one that does not. So no recursion of generated code goes
  unmeasured.
- **The runtime does not call itself**, in the 432 functions whose
  first line a script could read: none names itself in its body.
  Mutual recursion was not looked for.
- **Unwinding** needs nothing: the measure is of an address, and a
  `die` that leaves frames leaves the stack shorter.
- **Under ASan** the measured stack is the real one: the four tests
  fault with D68's words and ASan reports nothing.
- **The programs that die today fault with the prototype**: every
  `exit 139` in finding 1's table is `recursion too deep` under it.

## What was run, and what was not

- The four tests that reach the limit, on the prototype and on both
  alternatives, under gcc, clang and the sanitizers.
- The whole golden suite on the own-stack alternative: 4,457 tests,
  0 failed under gcc, and 0 failed under clang.
- Not run: anything on a Mac or on arm64; the suite under the
  sanitizers on either alternative; `stack.sh`'s 24 runs on the
  alternatives; `frames.py`. The cost of a thread's start was not
  measured.
