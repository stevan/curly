#!/usr/bin/env python3
# Writes step 20b's golden tests (split, D356, D357, D359) from a table
# written by hand. A `same` test's .expected is perl's (`make oracle`); a
# `fault` test's is worked out here, from what the program prints before
# the fault and the line the fault names. Nothing here asks the compiler.
# What perl does with each is from the probes of 2026-12-03 (TRAPS T891 to
# T924, briefs/claims20.py).
#
#     python3 docs/briefs/step20b-tests.py 8900
import sys

T = []
def t(name, kind, why, body, out='', fault=None, at=None):
    T.append((name, kind, why, body, out, fault, at))

V = 'use v5.42;\n'
U = 'use v5.42;\nuse utf8;\nuse open ":std", ":encoding(UTF-8)";\n'
SHOW = 'sub show (@l) {\n    return join("|", map { defined($_) ? "[$_]" : "u" } @l);\n}\n'

t('split-basic', 'same', 'D356: fields by a pattern; trailing empty fields go, -1 keeps them; a leading one stays; // between characters; a separator of some length first.',
  V + SHOW + 'say show(split /,/, "a,b,,c,,");\nsay show(split /,/, "a,b,,c,,", -1);\nsay show(split /,/, ",a");\nsay show(split //, "abc");\nsay show(split //, "abc", 2);\nsay show(split //, "abc", -1);\nsay show(split /\\s*/, " a b");\nsay show(split /\\b/, "a b");\nsay show(split /,/, "");\nsay show(split /,/, "", -1);\nsay show(split(/;/, "x;y"));\n')
t('split-awk', 'same', "T893, T924: a string of one space, however written, is awk's way; the pattern of one space is not; blanks before the limit counts; perl's blanks past ASCII.",
  U + SHOW + 'say show(split \' \', "  a b  c ");\nsay show(split " ", "  a b  c ");\nsay show(split "\\x20", " a b");\nsay show(split q( ), " a b");\nsay show(split / /, " a b");\nsay show(split m{ }, " a b");\nsay show(split \' \', "a b ", -1);\nsay show(split \' \', "a b c", 2);\nsay show(split \' \', "  a b ", 1);\nsay show(split \' \', "   ", -1);\nsay show(split \' \', "a\\x{a0}b\\x{2028}c\\x{85}d\\te\\nf");\nsay show(split /\\s+/, "  a b");\n')
t('split-strings', 'same', 'D356: a string none of whose characters a pattern reads is the pattern of them; the empty string is //.',
  V + SHOW + 'say show(split ",", "a,b");\nsay show(split "::", "A::B::C");\nsay show(split "\\t", "a\\tb");\nsay show(split "#", "a#b");\nsay show(split "}", "a}b");\nsay show(split "-", "a-b-");\nsay show(split "ab", "xaby");\nsay show(split "  ", "a  b c");\nsay show(split "", "abc");\n')
t('split-start', 'same', 'T892, T915: a pattern that is ^ and nothing more, however written, is ^ under /m; nothing else is.',
  V + SHOW + 'say show(split /^/, "a\\nb\\nc");\nsay show(split /(?:^)/, "a\\nb\\nc");\nsay show(split m{ ^ }x, "a\\nb");\nsay show(split /^/, "a\\n\\nb\\n");\nsay show(split /^a/, "a\\na\\nb");\nsay show(split /^|,/, "a\\nb,c");\nsay show(split /(^)/, "a\\nb");\nsay show(split /^/, "\\nab\\n", 2);\n')
t('split-empty-matches', 'same', "T894: a match of no length is never where a field begins, and the matcher looks for a longer one there.",
  V + SHOW + 'say show(split /|a/, "xaby");\nsay show(split /a|/, "xaby");\nsay show(split /x*/, "axxb");\nsay show(split /x*/, "abc");\nsay show(split /(b*)/, "abbbc");\nsay show(split /b*/, "abbbc");\nsay show(split /x??/, "ab");\nsay show(split /(?:)/, "ab");\n')
t('split-captures', 'same', 'T895, T914: the captures between the fields, undef for a group that took no part; trailing empty values go, captures too, unless a limit is given.',
  V + SHOW + 'say show(split /(,)/, "a,b");\nsay show(split /(-)|(\\+)/, "a-b+c");\nsay show(split /(,)(x)?/, "a,b,");\nsay show(split /(x)/, "x");\nsay show(split /(x)/, "x", -1);\nsay show(split /,(a*)/, "x,");\nsay show(split /,()/, "a,b,");\nsay show(split /(,)()/, "a,");\nsay show(split /(,)/, "a,b,", -1);\nsay show(split /(a)|b/, "xaybz");\n')
t('split-limits', 'same', 'D357: a limit above 0 is at most that many fields, the trailing ones kept; below 0 no bound; 0 none; captures do not count.',
  V + SHOW + 'say show(split /,/, "a,b,c", 0);\nsay show(split /,/, "a,b,c", 1);\nsay show(split /,/, "a,b,c", 2);\nsay show(split /,/, "a,b,c", 99);\nsay show(split /,/, "a,b,c,,", 4);\nsay show(split /,/, "a,b,c", -2);\nsay show(split /(,)/, "a,b,c", 2);\nsay show(split /,/, "a,b,c", 0x2);\nmy $l = 2;\nsay show(split /,/, "a,b,c", $l);\nsay show(split /,/, "a,b,c", -$l);\n')
t('split-unseen', 'same', 'T891, T919: assigned to a list of scalars, a split with no limit, or 0, has one more than their number; not with an array, another item, a slice.',
  V + SHOW + 'my ($a1, $b1, $c1) = split /,/, "a,b,,,";\nsay show($a1, $b1, $c1);\nmy ($p, undef, $r) = split /,/, "a,b,,,";\nsay show($p, $r);\nmy @x;\n($x[0], $x[1], $x[2]) = split /,/, "a,b,,,";\nsay show(@x);\nmy %h;\n($h{a}, $h{b}, $h{c}) = split /,/, "a,b,,,";\nsay show(@h{"a", "b", "c"});\nmy ($s, $t, $u) = (split /,/, "a,b,,,");\nsay show($s, $t, $u);\nmy ($d, $e, $f) = ((split /,/, "a,b,,,"));\nsay show($d, $e, $f);\nmy ($g, $i, $j) = split /,/, "a,b,,,", 0;\nsay show($g, $i, $j);\nmy ($k, $m) = split //, "ab";\nsay show($k, $m);\nmy ($q, $w, $z) = split //, "ab";\nsay show($q, $w, $z);\nmy ($head, @rest) = split /,/, "a,b,,";\nsay show($head, @rest);\nmy ($v1, $v2, $v3) = (split(/,/, "a,,,"), "z");\nsay show($v1, $v2, $v3);\nmy ($y1, $y2) = (split /,/, "a,,,")[0, 1];\nsay show($y1, $y2);\nmy %g;\n@g{"a", "b"} = split /,/, "a,,,";\nsay show(@g{"a", "b"});\nmy ($n1, $n2, $n3) = split /,/, "a,b,c,d", 2;\nsay show($n1, $n2, $n3);\n')
t('split-count', 'same', 'D359, T923: where one value is wanted, how many values; in a test; from a sub, by its caller.',
  V + 'my $n = split /,/, "a,b,c";\nsay $n;\n$n = split /,/, "a,b,,,";\nsay $n;\n$n = split /,/, "a,b,,,", -1;\nsay $n;\n$n = split //, "";\nsay $n;\nsay "some" if split /,/, "a";\nsay "none" unless split /,/, "";\nsub parts ($s) {\n    return split /,/, $s;\n}\nmy $c = parts("a,b,c");\nmy @p = parts("a,b");\nsay "$c @p";\nsub pick ($k, $s) {\n    return $k ? split(/,/, $s) : ();\n}\nmy @q = pick(1, "x,y");\nmy $m = pick(1, "x,y,z");\nsay "@q $m";\nmy $words = split \' \', "  one two three ";\nsay $words;\n')
t('split-topic', 'same', 'D330: split /.../ splits $_, and split alone is awk\'s way of $_, where a for, a map or a grep gives it.',
  V + 'for ("a b  c") {\n    my @w = split;\n    say scalar(@w), " $w[2]";\n}\nfor ("x,y") {\n    my @f = split /,/;\n    say "@f";\n}\nmy @pairs = map { [split /=/] } split /,/, "x=1,y=22";\nsay $pairs[1][0], $pairs[1][1];\n')
t('split-flags', 'same', 'D226: the flags i, m, s and x on split\'s pattern.',
  V + 'sub show (@l) {\n    return join("|", @l);\n}\nsay show(split /A/i, "xaYAz");\nsay show(split / , /x, "a,b");\nsay show(split /$/m, "a\\nb\\n");\nsay show(split /$/, "a\\nb\\n");\nsay show(split /a.b/s, "1a\\nb2");\nsay show(split /\\d/, "a1b22c");\n')
t('split-values', 'same', 'D356: the string is made a string as =~ makes one: a number, an expression; what a split gives are new strings.',
  V + 'say join("|", split /\\./, 3.14);\nsay join("|", split /3/, 12345);\nsay join("|", split /,/, join(",", "a", "b"));\nmy $s = "a,b";\nmy @p = split /,/, $s;\n$p[0] = "z";\nsay "$s @p";\n$s = "c";\nsay "@p";\nmy @c = sort { $a cmp $b } split //, "bca";\nsay "@c";\nsay join("", reverse split //, "abc");\nfor my $f (split /,/, "a,b,,") {\n    print "[$f]";\n}\nprint "\\n";\nmy @a = split /,/, "a,b";\npush @a, split /;/, "c;d";\nsay "@a";\nsay scalar(@a);\n')
t('split-order', 'same', 'D14: the string, then the limit; a variable is read when the split runs.',
  V + 'my $s = "a,b";\nsub later () {\n    $s = "x,y,z";\n    return 0;\n}\nmy @l = split /,/, $s, later();\nsay "@l";\n')
t('split-programs', 'same', 'D356, D357: the lines a Perl programmer writes: a key and a value, words, characters, a line of fields.',
  V + 'my %conf;\nfor my $line ("name = Ada", "lang=Perl", "year =1815") {\n    my ($k, $v) = split /\\s*=\\s*/, $line;\n    $conf{$k} = $v;\n}\nsay join(", ", map { "$_=$conf{$_}" } sort keys %conf);\nmy $text = "the quick brown fox jumps";\nmy @words = split \' \', $text;\nsay scalar(@words), " words, longest: ", (sort { length($b) <=> length($a) || $a cmp $b } @words)[0];\nmy %seen;\n$seen{$_}++ for split //, "mississippi";\nsay join("", map { "$_$seen{$_}" } sort keys %seen);\nmy ($date, $time) = split \' \', "2026-12-03 10:31:22";\nmy ($y, $mo, $d) = split /-/, $date;\nmy ($h, $mi) = split /:/, $time;\nsay "$d/$mo/$y $h:$mi";\nmy @row = split /,/, "1,,3,", -1;\nsay scalar(@row);\n')

# ---- faults
t('split-fault-undef', 'fault', 'D48: undef where a string is wanted, as split reads its string; perl warns and gives no fields.',
  V + 'say "before";\nmy $u;\nmy @f = split /,/, $u;\nsay scalar(@f);\n', out='before\n', fault='undef where a string is wanted', at='my @f')
t('split-fault-limit-num', 'fault', 'T908: a limit that is not an Int; perl takes 2.5 for 2, in silence.',
  V + 'my $l = 2.5;\nmy @f = split /,/, "a,b,c", $l;\nsay scalar(@f);\n', fault="split's limit is not a whole number: perl takes it for one, in silence", at='my @f')
t('split-fault-limit-string', 'fault', 'T908: a limit that is a string of digits, which perl takes for the number.',
  V + 'my $l = "2";\nmy @f = split /,/, "a,b,c", $l;\nsay scalar(@f);\n', fault="split's limit is not a whole number: perl takes it for one, in silence", at='my @f')
t('split-fault-count-captures', 'fault', "T912, D359: a sub gives back a split whose pattern captures to a caller that wants one value; perl's count may not be its list's.",
  V + 'sub fields ($s) {\n    return split /(,)/, $s;\n}\nmy @l = fields("a,b");\nsay scalar(@l);\nmy $n = fields("a,b");\nsay $n;\n', out='3\n', fault="split where one value is wanted, with a pattern that captures: perl's count is not its list's (T912)", at='return split')
t('split-fault-icase', 'fault', 'D230: split under /i of a string with a character past ASCII; perl folds by Unicode\'s tables.',
  U + 'my @f = split /k/i, "ak\\x{212A}b";\nsay scalar(@f);\n', fault='a match without regard to case of a string with a character past ASCII', at='my @f')
t('split-fault-reference', 'fault', 'D112: a reference where a string is wanted; perl splits its address.',
  V + 'my $r = [1];\nmy @f = split /x/, $r;\nsay scalar(@f);\n', fault='a reference where a string is wanted', at='my @f')
t('split-fault-frozen', 'fault', 'D80: a split into an element of the array a foreach is over, which perl\'s loop variable would show.',
  V + 'my @a = ("a,b", "c");\nfor my $v (@a) {\n    ($a[1]) = split /,/, $v;\n}\n', fault='an array was changed while a foreach is over it', at='($a[1])')

# ---- found by breaking the runtime on purpose: what the matcher remembers
# at the byte a match ended at is forgotten before the next search (D240);
# without it these differ, each a lazy quantifier (briefs/step20b-mutations.py)
t('split-lazy', 'same', 'D240, T894: lazy quantifiers in split, where the next search goes again through places the last match went through.',
  U + SHOW + 'say show(split /[^\\x{e9}_]*?/, " a");\nsay show(split / {0,2}[^\\wa-c_]??/, "\\x{e9}\\x{e9}Bcaba ,a-\\n- ");\nsay show(split /[\\s]*?/, "-b;a \\x{663}bb_  a\\x{e9};", -1);\nsay show(split /a{0,2}\\s*?/, "\\x{a0}a\\x{a0}");\nsay show(split /x*?/, "axxb");\nsay show(split /(?:a|b)*?/, "abab", -1);\n')


def write(first):
    n = first
    for name, kind, why, body, out, fault, at in T:
        program = (f'# kind: fault\n# {why}\n' if kind == 'fault' else f'# {why}\n') + body
        path = f't/{n}-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        if kind == 'fault':
            line = program.count('\n', 0, program.index(at)) + 1
            open(path + '.expected', 'w', encoding='utf-8').write(f'{out}fault: {fault} at {path}.pl line {line}.\nexit: 1\n')
        n += 1
    return n


if __name__ == '__main__':
    print(write(int(sys.argv[1])) - 1)
