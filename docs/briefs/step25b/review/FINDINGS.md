# The adversarial review of step 25b's proposal (2026-12-03)

A reader who did not write the proposal (`PLAN.md`, "25b: what is in a
container"), given it, 25a as built, perl 5.42 and the compiler, asked
for an element outside a stamped container's type, or a typed scalar
outside its own, that the text's rules would not stop. Nothing of 25b
is built, so each typed program here has an erasure written by hand
beside it; perl and the compiler as it is agree on every erasure. Each
was rerun by the proposer. What each means is its row of `TRAPS.md`,
"Found by the review of step 25b's proposal".

| Finding | Kind | Directory | Trap, and what it changed |
|---|---|---|---|
| 1. `OP=` and `++` make an element undef before the right side runs, and a `die` caught leaves it | hole | `f1-made-then-died/` | T957: an element is of its type or undef, always (Q2) |
| 2. A read called "a `T`" goes through `?:` and `\|\|` as proven | hole, in the wording | `f2-read-through-ternary/` | T958: a read is a `Maybe[T]`, tested only where it is written at a typed place (Q3) |
| 3. A named sub pushes to a file's array before its `my` | gap, a hole in the obvious build | `f3-before-its-my/` | T959: the stamp goes on as the block is made (Q1) |
| 4. Adoption: the order of two calls that only read decides whether a program runs; an empty array is whoever's saw it first; a store through `ArrayRef[Num]` of an adopted `Int` array faults | note, the case against Q4's first answer | `f4-adoption-order/` | T960: a reference's type is the stamp exactly, and `[ ... ]` at a typed place is born with it (Q4) |
| 5. A file with no annotation faults at its own `push` after another file's sub adopted its array | rule 3, arguable | `f5-untyped-module/` | T961: the same |
| 6. A count by index, a memo, a sieve and `$#buf = 7` each stop at their first out-of-order store | note | `f6-holes-idioms/` | T962: with T957, a hole is not a fault (Q2) |
| 7. A read of `my Int @dense` compiled where one of `my Maybe[Int] @sparse` was refused | gap | `f7-maybe-reads/` | Gone with Q2: `Maybe[T]` of an element says nothing, and is refused |
| 8. `my Point @ps` and, with a package `Int`, `my Int @a` are Perl unerased; the other forms die compiling | note | `f8-perl-syntax/` | T963: a row of `DIFFERENCES.md` |
| 9. The measurement's append test stood in the wrong function, its read test tested a missing element, it measured no memory though it said so, and a rerun had the other sign | note | `f9-measure/` | The script mended, a third run made, and the proposal's "cheap" withdrawn: bounded at about 5%, no tighter |
| 10. The table: every row holds; row 10 as printed did not compile (a `my` left out) | note | `f10-table/` | The row replaced |
| 11. Undecided: `Any` as an element's type; `:repr` instances, `@ARGV`, `%ENV`; copies; `@a = ()`; a block made each time round a loop; a deleted pair's slot; the static types of `\@a`, a slice, `keys`, `values` | gaps | `f11-repr-instance/` | Each has a line under "What the answers above settle besides" |

Tried, and held: no element is written but through its container (a
loop's variable and `$_` are read-only, `\$a[1]` is refused, `$_[0]`
is not in the language); `delete $a[i]`, `local`, `each`, `weaken` and
`chomp` of an array are refused; changing a container under a
`foreach` faults; `=` with a dying right side leaves no element; a
store through an element that makes a container ends in the ordinary
put; `sort`, `reverse`, `splice` and slices copy values with their
tags; adoption, for all the case against it, left no typed scalar
pointing at a container with an element outside its type in any order
tried.
