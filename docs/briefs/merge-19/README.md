# The merge of step 19 into main (2026-11-28)

`cases.py` runs each of its programs under perl 5.42 and under the
compiler with step 21b's reader's driver (`../step21b-review/reader/both.py`):
each side in a fresh directory holding the same files, stdin
`one=1\ntwo=2\n0`, a collection at every allocation and poison on, and
stdout, stderr, the exit status and every file left compared.

    python3 docs/briefs/merge-19/cases.py [-v]

The programs are where step 19's matching meets what main had and the
branch never saw: `m`, `s`, `y`, `tr` and `q` as hash keys and as the
names of methods, `my method`s and fields (17a); the slash as division
after a method's name, `time`, a call and `scalar(...)`; `=~` and `!~`
beside 22's `~`, `&`, `|`, `^`, `<<`, `>>` and `|=`, beside `isa`; a
match of an object, a reference, a handle, a sub's reference and undef;
a match in a method, on a field, in `ADJUST` and in a field's default,
`/g` in methods and closures called again; 21's lines from stdin and a
file matched, `%ENV`, `@ARGV`, `exit`, `printf STDERR`, `$!` in a
string, D279; 16d's case escapes and `\Q` in a pattern and before one,
`sort(...)`, `do { } while`, `undef`, `scalar reverse`, `substr` of
four, `$#a = N`, `__LINE__`; D245 to D247 beside a match.

On the merged tree, with every fix of the merge in: **95 programs, 64
the same as perl, 17 a fault, 14 refused, no WRONG.** Every fault and
refusal is a rule of the language's (D48, D112, D178, D204, D229, D233,
D245, D246, D247, D250, D260, D222, D262, D279, D18) where perl prints
on or warns. **One WRONG of the merge was found here, T721** (D291): a
match under `/g` given back to a call for nothing, which perl matches
once, moving `pos` (`sub f() { return $s =~ /a/g } f();` and then a
list match finds 2 of 3); the merged tree printed 3, and D245's fault
holds for it now (6905); the programs of its section were added after
it was mended.
