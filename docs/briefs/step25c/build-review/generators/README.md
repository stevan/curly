# The generators of the review of step 25c's build

Each writes programs under `CURLY_OUT` (default `/tmp/rev25c/out`),
compiles them with the tree at `CURLY_HERE` (default this one), runs
them with `CURLY_TYPE_CHECK_ALL=1 CURLY_GC_STRESS=1`, runs perl (the
roles perl for a role) on the erasure, and writes one JSON line a
program to the file beside `CURLY_OUT`: `refused`, `same`, `fault`,
`INTERNAL`, `WRONG` or `COMPILER-INTERNAL`. `CURLY_RT_OBJ` set to one
path makes a run four times shorter. Nothing is written in the tree.

- `kept.py [REGEX] [OUT.jsonl]`: D385. Who declares the type (11 ways)
  by how the object's class is under it (3 or 6) by who gives the class
  its method (6, or 9 with no type) by the type it says (7) by an empty
  class below or not: 4,320 layouts, each with 16 receivers.
- `drawn.py FROM TO`: D385 again, hierarchies drawn at random by seed.
- `under.py`: what is "under" what, 22 types by 22, each accepted pair
  run with every value of the lower type.
- `taken.py [REGEX] [OUT.jsonl]`: D385's parameters and D386: 11
  signatures above by 25 below, called with nine lists of arguments.
- `front.ts ROOT OUT FILES...`: the passes of the tree at ROOT over
  every file, the C's checksum or the refusal, for comparing two trees.

Made to fail on purpose: with the one line of `types.ts` that calls
`keeps` taken out of a copy of the tree, `drawn.py 0 40` gives 6
`INTERNAL` of 40, and `kept.py` 14 of the 16 receivers of each layout
it had refused (the other two are the receivers the documents do not
call typed: an element through a reference, and a call that is a
sub's `return`).
