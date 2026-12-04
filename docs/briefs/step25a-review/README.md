# The adversarial review of step 25a's build (2026-12-03)

A reader who did not write the build, given `types.ts`, `type.c`, the
decisions (D365 to D373), `LANGUAGE.md`'s "Types" and perl 5.42, asked
for a typed place holding a value outside its type with nothing refused
and nothing faulted. `CURLY_TYPE_CHECK_ALL` makes one visible: a value
that got in untested fails the next test the checker called proven, as
`internal:`. Each finding was rerun by the builder.

| Finding | Kind | Directory | What was done |
|---|---|---|---|
| 1. A store through a typed variable that is undef makes a container in it: `my Maybe[Int] $m; $m->[0] = 1;`, and `->{k}`, `push @$m`, `@$m = ...`, `$$m = 5`, `%$m = ...`, of a `my`, a parameter and a field | hole | `f1-autovivify/` | T956, D373.11: the variable is tested where the runtime makes the container; t/9349 to t/9352, and t/9205 for the stores that are right |
| 2. Which whole numbers are an `Int`: `10 / 2 + 0` and `5.0 + 0` pass, `2.5 + 2.5`, `-(10 / 2)` and `"5.0" + 0` do not, `"5e0" + 0` does; perl prints 5 for each | gap in `LANGUAGE.md` | `f2-int-or-num/` | Said there. The checker was right: each is a `Num` to it, and tested |

Tried, and held: every row of `RESULTS` over undef, a reference, a Bool,
an object and the empty string, 61 expressions by 5 operands, each moved
through a proven place under the knob; the integers' edges; every other
implicit write (`chop`, `substr`, `tr`, `s///`, `open`, a loop's
variable, every form of reference); a typed variable read before its
`my` has run, by modifiers, loops, `ADJUST` and field defaults; list
assignment in every shape; every way out of a sub with `returns`;
parameters and their defaults; fields, readers, writers and roles'
fields in several classes; the subtype and join rules, `:repr` classes
among them; closures; modules; the erasure with tabs, characters past
ASCII, heredocs, `s///e` and text that looks like an annotation in
strings, comments, pod and after `__END__`; some forty malformed
annotations, each refused with a position; and programs with no
annotation against the compiler of before the step, which agree on all
but `my Dog $spot = Dog->new` of a class `Dog`, refused then and
accepted now, printing what perl prints.
