# The adversarial review of step 25's proposal (2026-12-03)

Two readers who did not write the proposal (`PLAN-ARCHIVE.md`, "25: the
proposal"), each given it, perl 5.42 and the compiler as it stands, and
neither given the other's findings or the proposer's reasoning. Nothing
of step 25 was built, so each attacked the text: `erasure/` asked for a
program the three rules or Q7's checks would let through, `soundness/`
for a typed place left holding a value outside its type with nothing
refused and nothing tested. Every program here was rerun by the proposer
under perl and the compiler; what each means is its row of `TRAPS.md`,
"Found by the review of step 25's proposal".

No WRONG in step 25 as proposed: in every finding the annotated program,
as the text would compile it, prints what perl prints of its erasure.
Each hole is a WRONG at step 26, which removes tests on the checker's
word, and each would trip the proposal's own knob on a correct program.

| Finding | Kind | Directory | Trap |
|---|---|---|---|
| 1. A typed `my` of a file is read as undef by a named sub called before the `my` has run (found by both) | hole | `erasure/f1-undef-before-init/`, `soundness/01-read-before-initialiser/` | T942 |
| 2. `returns T` says nothing of a call where a list is wanted: a short list, an array returned, a bare `return` | gap | `erasure/f2-returns-list/` | T943 |
| 3. "As many blanks" and "every line where it was" disagree for an annotation over lines; a comment inside a type | gap | `erasure/f3-multiline/` | T944 |
| 4. `my CLASS $x` is Perl that perl runs, and Q4 and Q5 refuse or fault it; stock perl dies of a signal on one unerased form | gap, in what the documents were to say | `erasure/f4-my-class-is-perl/` | T945 |
| 5. The table's heading left out `use experimental "class"`; "every form but one" is two (`for my CLASS $x`) | note | `erasure/f5-table/` | none: the table is mended |
| 6. A package named `Int` is in the language, and makes `my Int $x` Perl unerased | note | `erasure/f6-package-named-type/` | T946 |
| 7. What Q7's three checks do not hold: a compiler that parses a type and ignores it; P itself against perl where perl takes P; every tool that hands a `.pl` to perl | note | none | none: two checks added |
| 8. `int` and `abs` give a Num past the Ints | hole | `soundness/02-int-is-not-Int/` | T947 |
| 9. `length` of undef is undef | hole | `soundness/03-length-of-undef/` | T948 |
| 10. Builtins that write their argument: `chop`, `substr` with four arguments, `open`'s first, `++` on a Bool | hole | `soundness/04-changers/` | T949 |
| 11. Compound assignment is not named: `/=`, `**=`, `.=`, `x=`, `-=`, `\|\|=`, `//=` | gap | `soundness/05-compound-assignment/` | T950 |
| 12. A list assignment with too few values stores undef in the targets left over | gap | `soundness/06-list-assignment-short/` | T943 |
| 13. `returns T` with `return;`, an empty body, a last statement that is not a `return`, a list `return` in a list call | gap | `soundness/07-returns-without-a-value/` | T951 |
| 14. Where a parameter or a `:param` field is tested: at the call by position it is a hole (a code reference, an empty array among the arguments, `new(@args)`, a method call) | gap | `soundness/08-where-a-parameter-is-tested/` | T952 |
| 15. Result rows where the guess is wrong: `**`, `&&` and `\|\|`, `srand`, `open`, unary `+`, a line read | gap | `soundness/09-rows/` | T953 |
| 16. `\` of a typed field or parameter writes through, as of a `my`; a `:repr` instance does not carry the object's tag | to be said | `soundness/10-notes/` | T954 |

Tried, and held: no program that is Perl and accepted today would be
read as annotated (every place a type may stand was checked against what
perl allows there); blanks never change the token beside them; a type's
fault cannot be caught; aliasing from untyped code is closed once `\` is
(a loop's variable, `$_` and `$a` are read-only already); `Class->new`
is always that class's object; fields are initialised before any
`ADJUST`; `Int <: Num <: Str` is sound as tags with nothing converted;
`+`, `-`, `*` on two Ints, `%`, the bit operators, `<=>`, `cmp`,
`index`, `ord`, `hex`, `oct` and the counts are Ints, every comparison
a Bool, `.`, `x`, `join`, `sprintf`, `lc`, `substr` and a quoted string
always strings.

Three refusals that will hurt, and are not holes: `my Bool $ok = 1;`
`return 1` from a `returns Bool`; and `while (my Str $line = <STDIN>)`,
which must be `Maybe[Str]` and is then no `Str` inside the loop without
Q5 (b).

`erasure/` has no report of its own: its reader's was handed back as
text and is this table's rows 1 to 7; `soundness/REPORT.md` is the
second reader's.
