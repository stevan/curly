# The merge of step 21 into main (2026-11-28)

`cases.py` runs each of its programs under perl 5.42 and under the
compiler with step 21b's reader's driver (`../step21b-review/reader/both.py`):
each side in a fresh directory holding the same files, stdin `one\ntwo\n0`,
a collection at every allocation and poison on, and stdout, stderr, the
exit status and every file left compared.

    python3 docs/briefs/merge-21/cases.py [-v]

The programs are where step 21 meets what main had and the branch never
saw: T700's watermark beside method calls, `new`, readers, `ADJUST` and a
field's default (17a); a handle in a field, handed to a method, `print {
$self->out } ...`, `open` on a field, `$!` and `die` in a method, D279 in
a method, D287 through a method call; perl's errno (D272) beside step
22's `sqrt`, `log`, `exp`, `sin`, `cos`, `atan2`, `**`, `int`, `abs`,
`hex`, `oct`, `rand`, `srand`, `time` and the bit operators, with and
without an underflow (D151), constant and at run time; 16d's `EXPR or
die`, `or return`, `or next`, `or last`, `sort(...)`, `do { } while`,
`undef $fh`, `scalar reverse`, `substr` of four, `$#a = N` and the case
escapes beside handles and `<$fh>`; D245 to D247 beside a readline.

On the merged tree, with every fix of the merge in: **124 programs, 87
the same as perl, 23 a fault, 14 refused, no WRONG.** Every fault and
refusal is a rule of the language's (D55, D107, D112, D151, D212,
D222, D245, D246, D247, D250, D260, D276, D279, D287, the freeze, T135)
where perl prints on or warns. One WRONG of the merge was found by the
golden suite and not by these (T720, below); the programs of its
section were added after it was mended, and the first of them prints
what perl does not on the tree before the mend.

What the merge decided from them: a method call and a `new` set the
watermark as a sub's call does (6900, 6901); `open(...) or return` and
its kin are D260's (D290, 6902); `do { } while ($l = <$fh>)` is tested
with `defined`, as perl tests it; a sub called for nothing that gives
back `(<STDIN>) x N` is D245's fault (6903), where step 21a's T521 had
it read one line.
