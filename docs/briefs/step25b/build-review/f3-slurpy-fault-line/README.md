GAP (LANGUAGE.md: "A typed slurpy parameter tests each argument as the sub
is entered, and the fault names the line of the call"; D380): with no
typed scalar parameter in the signature, a `//=` or `||=` default before
the slurpy leaves its own line in cx->line, and the fault names it.

    $ ./line 1      # the call is on line 13, the default on line 2
    fault: type: an element of an Int array was given a Str at line.pl line 2.
    $ ./line 2      # the same with a typed scalar parameter first: line 14, the call's
    fault: type: an element of an Int array was given a Str at line.pl line 14.

genSub in compiler/src/codegen.ts: `typed` (which declares line_in and
restores cx->line) looks at `names.types.decls` of the scalar parameters
only, and nothing sets cx->line = line_in before rt_slurp / rt_slurp_hash.
