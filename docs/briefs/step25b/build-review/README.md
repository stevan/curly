# The adversarial review of step 25b-i's build (2026-12-03)

A reader who did not write the build, given the decisions (D374 to
D380), `LANGUAGE.md`'s "Arrays and hashes", `types.ts`, the runtime's
`held` and `kept` and every call of them, and perl 5.42, asked for an
element outside a stamped container's type, a typed scalar outside its
own, or a program with no annotation that the step changed.
`CURLY_TYPE_CHECK_ALL` is what makes a hole visible: every read of a
stamped container is held to the stamp under it. Each finding was
rerun by the builder.

**No hole, no wrong output, no program with no annotation changed, no
crash.** Three gaps, where the build did not do what D380 or
`LANGUAGE.md` said:

| Finding | Directory | What was done |
|---|---|---|
| 1. Five reads the knob did not hold to the stamp: a hash's slice, its `delete`, its element in a `foreach`, an array's slice, what `splice` takes out. Shown on a copy of the runtime with two stores' tests taken out: eleven shapes of read handed a Str out of an Int container and nothing said | `f1-knob-reads-not-kept/` | `kept` at each (D381.2) |
| 2. A role's stamp given what is no object faulted `does of what is no object`, `does`'s own words, and so did a role-typed scalar (25a's); the knob's `internal:` was lost the same way | `f2-role-stamp-fault-words/` | A type asks `does` only of an object (D381.5); t/9339 and t/9486 |
| 3. A typed slurpy parameter's fault named the line of a default that ran before it, not the call's | `f3-slurpy-fault-line/` | The call's line is put back before the slurpy is filled; t/9487 |

Notes, in `notes/`: the oracle's regular expression missed `my Int@a`
(no blank) and a type with a comment between it and its variable (a
type now stands on its variable's line, D381.4; t/9452); `my Str $name
= $names[1] || "anon";` was refused, and is taken now (D381.3);
`my Int $len = length($names[0]);` is refused, a `Maybe[Int]`, rightly
by D376 and an ordinary line all the same; `docs/guts/page.html` does
not draw the stamp.

Tried, and held: every `items[...] =` and `append(` of the runtime
read against the generator, the places with no test receiving only a
list of the runtime's own; every way of storing, through the name and
through a reference, under the knob and against perl; every place a
typed container is made, a fresh block each time round a loop and each
call among them; `rt_stamp` never asked of a block that is not new;
class and role element types, a role of a role, `:repr` classes, a
class declared after the container and one in a module; about 110
static cases, with no `internal:` and no crash; 563 existing tests
under clang's sanitizers with the collector's stress and the knob;
the existing tests and examples with every container declared `Str`,
`Int`, `Num` or `ArrayRef` (1,065 the same as their `.expected`, 265
stopped on a type with what they printed before it perl's, 350
refused, none `internal:`); and 600 generated programs over ten
element types and some seventy shapes of store, against perl on the
erasure: 138 the same, 455 stopped on a fault with perl's output
before it, 7 refused, none differing.
