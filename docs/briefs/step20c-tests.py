#!/usr/bin/env python3
# Writes step 20c's golden tests (s///, D352 to D355, D360, D361, D364)
# from a table written by hand. A `same` test's .expected is perl's (`make
# oracle`); a `fault` test's is worked out here, from what the program
# prints before the fault and the line the fault names. Nothing here asks
# the compiler. What perl does with each is from the probes of 2026-12-03
# (TRAPS T896 to T938, briefs/claims20.py).
#
#     python3 docs/briefs/step20c-tests.py 9000
import sys

T = []
def t(name, kind, why, body, out='', fault=None, at=None, env=None):
    T.append((name, kind, why, body, out, fault, at, env))

V = 'use v5.42;\n'
U = 'use v5.42;\nuse utf8;\nuse open ":std", ":encoding(UTF-8)";\n'

t('subst-basic', 'same', 'T896, T897: the count, an Int; false for none, and in a list one value; /g every match a list /g finds; a number made a string.',
  V + 'my $s = "hello world";\nmy $n = $s =~ s/o/0/g;\nsay "$s $n";\n$n = $s =~ s/x/y/;\nsay "[$n]";\nmy @l = ($s =~ s/x/y/);\nsay scalar(@l), "[$l[0]]";\n@l = ($s =~ s/l/L/g);\nsay "@l $s";\nmy $one = "aaa";\nsay $one =~ s/a/b/;\nsay $one;\nmy $num = 12;\n$num =~ s/1/x/;\nsay $num;\nmy $f = 2.5;\n$f =~ s/\\./,/;\nsay $f;\n')
t('subst-global', 'same', 'T897: under /g the matches a list /g finds, an empty one after a match among them.',
  V + 'my $s = "baaac";\n$s =~ s/a*/x/g;\nsay $s;\nmy $t = "ab";\n$t =~ s/x*|a/-/g;\nsay $t;\nmy $u = "a\\n";\n$u =~ s/$/</g;\nprint $u;\nmy $v = "aaa";\n$v =~ s/a*?/-/g;\nsay $v;\nmy $w = "abc";\n$w =~ s/\\b/|/g;\nsay $w;\nmy $x = "a b  c";\nmy $n = $x =~ s/\\s+/_/g;\nsay "$x $n";\nmy $y = "aaaa";\n$y =~ s/aa/b/g;\nsay $y;\n')
t('subst-groups', 'same', 'D352: $1 to $9, ${1} and $& in a replacement are the match being replaced; what follows them is text.',
  V + 'my $s = "foo bar";\n$s =~ s/(\\w+) (\\w+)/$2 $1/;\nsay $s;\nmy $t = "ab";\n$t =~ s/(a)/[$&|$1]/;\nsay $t;\nmy $u = "foo";\n$u =~ s/(o)/${1}x/g;\nsay $u;\n$u = "foo";\n$u =~ s/(o)/$1::x/;\nsay $u;\n$u = "foo";\n$u =~ s/(o)/$1->x/;\nsay $u;\n$u = "foo";\n$u =~ s/(o)/$1x/;\nsay $u;\n$u = "foo";\n$u =~ s/(o)/${1}[0]/;\nsay $u;\nmy $v = "2026-12-03";\n$v =~ s/(\\d+)-(\\d+)-(\\d+)/$3.$2.$1/;\nsay $v;\nmy $w = "abcdefghij";\n$w =~ s/(a)(b)(c)(d)(e)(f)(g)(h)(i)/$9$8$7$6$5$4$3$2$1/;\nsay $w;\nmy $x = "hello world";\n$x =~ s/(\\w+)/\\u$1/g;\nsay $x;\n$x =~ s/(\\w+)/\\U$1\\E!/;\nsay $x;\nmy $y = "a-b";\n$y =~ s/(a)|(b)/[$&]/g;\nsay $y;\n')
t('subst-group-keys', 'same', 'D364: in a replacement a group is a key or an index, as a scalar variable is.',
  V + 'my %h = (a => "A", b => "B");\nmy $s = "a b";\n$s =~ s/(\\w)/$h{$1}/g;\nsay $s;\nmy @a = qw(z o t);\nmy $t = "1 2 0";\n$t =~ s/(\\d)/$a[$1]/g;\nsay $t;\nmy $u = "a b";\n$u =~ s/\\w/<$h{$&}>/g;\nsay $u;\nmy $r = { x => [10, 20] };\nmy $v = "1";\n$v =~ s/(\\d)/$r->{x}[$1]/;\nsay $v;\n')
t('subst-e', 'same', 'D353: /e, one expression, worked out where one value is wanted and made a string as . makes one; calls, $1 in strings, map.',
  V + 'my $s = "a5b12";\n$s =~ s/(\\d+)/$1 * 2/ge;\nsay $s;\nmy $t = "a1b2";\n$t =~ s/(\\d)/sprintf("%02d", $1)/ge;\nsay $t;\n$t = "a1b2";\n$t =~ s/(\\d)/$1 > 1 ? "big" : "small"/ge;\nsay $t;\nmy %h = (1 => "one");\nmy $u = "a1b2";\n$u =~ s{(\\d)}{$h{$1} // "?$1"}ge;\nsay $u;\nmy $v = "abc";\n$v =~ s/(b)/uc($1) x 3/e;\nsay $v;\nmy $w = "ab";\n$w =~ s/(a)/ join("", map { "$_$1" } 1..2) /e;\nsay $w;\nmy @a = (1, 2);\nmy $x = "x";\n$x =~ s/x/scalar(@a)/e;\nsay $x;\n$x = "x";\n$x =~ s/x/(1, 2)[1]/e;\nsay $x;\n$x = "x";\n$x =~ s/x/0.1 + 0.2/e;\nsay $x;\n$x = "x";\n$x =~ s/x/1 == 1/e;\nsay $x;\n$x = "x";\n$x =~ s/x/1 # a comment/e;\nsay $x;\nmy $y = "1.5";\n$y =~ s/(\\S+)/$1 * 2/e;\nsay $y;\nsub up ($c) {\n    return uc $c;\n}\nmy $z = "a b c";\n$z =~ s/(\\w)/up($1)/ge;\nsay $z;\nmy $n = 0;\nmy $c = "aaa";\n$c =~ s/a/$n++/ge;\nsay "$c $n";\n')
t('subst-e-lines', 'same', 'D353, T936: an /e replacement in brackets over several lines, with a comment and braces of its own.',
  V + 'my %h = (a => 1);\nmy $s = "xa";\n$s =~ s{(a)}{\n    # the next number\n    $h{$1} + 1\n}ge;\nsay $s;\nmy $t = "x";\n$t =~ s{x}{ "a{}" }e;\nsay $t;\nmy $u = "2 3";\n$u =~ s{(\\d)}\n    {$1 * $1}ge;\nsay $u;\n')
t('subst-place', 'same', 'D354, T928: a scalar variable, an element by name or through references, the scalar through a reference, a bracketed assignment; the place worked out once.',
  V + 'my %h = (k => "abc");\n$h{k} =~ s/b/B/;\nsay $h{k};\nmy @a = ("ab", "cd");\n$a[-1] =~ s/c/C/;\nsay "@a";\nmy $r = ["abc"];\n$r->[0] =~ s/b/B/;\nsay $r->[0];\nmy $deep = { list => ["ab"] };\n$deep->{list}[0] =~ s/b/B/;\nsay $deep->{list}[0];\nmy $q = "foo";\nmy $p = \\$q;\n$$p =~ s/o/0/g;\nsay $q;\n$p->$* =~ s/f/F/;\nsay $q;\n${$p} =~ s/F/G/;\nsay $q;\nmy $str = "The cat sat";\n(my $copy = $str) =~ s/cat/dog/;\nsay "$str / $copy";\nmy $line;\n($line = "  x  ") =~ s/^\\s+|\\s+$//g;\nsay "[$line]";\nmy @b = ("q");\n($b[0] = "ab") =~ s/a/A/;\nsay "@b";\nmy $i = 0;\nmy @c = ("x", "x");\n$c[$i] =~ s/x/$i++/e;\nsay "@c $i";\nmy %g = (a => "x", b => "x");\nmy $k = "a";\n$g{$k} =~ s/x/($k = "b")/e;\nsay "$g{a} $g{b} $k";\nmy $calls = 0;\nsub at () {\n    $calls++;\n    return 0;\n}\nmy @d = ("x", "x");\n$d[at()] =~ s/x/y/;\nsay "@d $calls";\n')
t('subst-store', 'same', 'T900: the place keeps its old value until the end, and is stored once, only when something was replaced; a die leaves it as it was.',
  V + 'my $s = "aaa";\n$s =~ s/a/$s/g;\nsay $s;\nmy $t = "aXa";\nsub peek () {\n    return $t;\n}\n$t =~ s/X/peek()/e;\nsay $t;\nmy $u = "aaa";\nmy $n = 0;\nsub boom ($x) {\n    $n++;\n    die "boom\\n" if $n == 2;\n    return "X";\n}\ntry {\n    $u =~ s/a/boom($&)/ge;\n}\ncatch ($e) {\n    print "caught $e";\n}\nsay $u;\nmy @a = ("x");\nfor my $v (@a) {\n    $a[0] =~ s/z/y/;\n    say $v;\n}\nmy $z = 1 / 3;\n$z =~ s/q/r/;\nsay $z * 3;\n')
t('subst-copy', 'same', 'T927: under /r the new string, or the value as it is when nothing matched, a number still; any one value on the left.',
  V + 'my $s = "abc";\nmy $r = $s =~ s/b/[$&]/r;\nsay "$r $s";\nmy $z = 1 / 3;\nmy $c = $z =~ s/z/y/r;\nsay $c * 3;\nmy $w = 0.1 + 0.2;\nmy $q = $w =~ s/z/y/r;\nsay $q == 0.3 ? "same" : "not";\nmy $n = 12;\nsay $n =~ s/1/x/r;\nsay "abc" =~ s/b/B/r;\nsay "a.b" =~ s/\\./::/gr =~ s/a/A/r;\nsub f ($x) {\n    return $x =~ s/a/b/r;\n}\nsay f("cat");\nmy @l = ("a b", "c d");\nsay join("|", map { s/ /_/r } @l);\nmy @t = map { s/^\\s+|\\s+$//gr } ("  a ", " b");\nsay join("|", @t);\nfor ("abc") {\n    my $u = s/b/X/r;\n    say "$u $_";\n}\nmy $v = "Hello, World";\nsay $v =~ s/[aeiou]//gir;\n')
t('subst-value', 'same', 'D355: an expression, where one value or a list is wanted; in a test, a loop, a sub, a list.',
  V + 'my $s = "--x";\nif ($s =~ s/^-//) {\n    say "yes $s";\n}\nmy $t = "a    b";\nwhile ($t =~ s/  / /) { }\nsay $t;\nmy $n = 1234567;\nwhile ($n =~ s/^(\\d+)(\\d{3})/$1,$2/) { }\nsay $n;\nmy $u = "ab";\nmy $what = ($u =~ s/a/x/) ? "changed" : "not";\nsay "$what $u";\nmy $v = "aaa";\nmy @l = (1, $v =~ s/a/b/g, 2);\nsay "@l";\nsub g ($x) {\n    my $c = $x;\n    return $c =~ s/a/b/g;\n}\nsay g("aaa");\nmy $p = "aXbXc";\nmy @parts;\npush @parts, $p =~ s/X/-/gr;\nsay "@parts";\nmy $x = "a";\nmy $y = ($x =~ s/a/b/) . $x;\nsay $y;\nmy $two = "aa";\nmy $sum = ($two =~ s/a/b/) + ($two =~ s/a/b/);\nsay "$sum $two";\nsay(("aaa" =~ s/a/b/gr));\nmy $m = "aaa";\nsay(($m =~ s/a/b/g));\n')
t('subst-flags', 'same', 'D226: the flags i, m, s and x on the pattern, with g; ^ under /m.',
  V + 'my $s = "Hello";\n$s =~ s/l/L/i;\nsay $s;\n$s =~ s/^h/j/i;\nsay $s;\nmy $t = "a\\nb\\n";\n$t =~ s/^/> /mg;\nprint $t;\nmy $u = "a b";\n$u =~ s/ a | b /X/xg;\nsay $u;\nmy $v = "a\\nb";\n$v =~ s/a.b/X/s;\nsay $v;\nmy $w = "a\\nb";\n$w =~ s/a.b/X/;\nsay $w;\nmy $x = "ABab";\n$x =~ s/a/-/gi;\nsay $x;\n')
t('subst-strings', 'same', 'D352, 11a: the replacement is a string by the rules a string has: escapes, case, an array, a backslash before / and $.',
  V + 'my $s = "a.b";\n$s =~ s/\\./\\n/;\nprint "$s\\n";\nmy $t = "a\\tb";\n$t =~ s/\\t/\\\\t/;\nsay $t;\nmy $u = "a";\n$u =~ s/a/\\x{41}\\101\\0/;\nsay length($u);\nmy $v = "x";\n$v =~ s/x/\\$&/;\nsay $v;\n$v = "x";\n$v =~ s/x/a\\/b/;\nsay $v;\n$v = "x";\n$v =~ s{x}{a/b};\nsay $v;\n$v = "x";\n$v =~ s{x}{{a}};\nsay $v;\nmy @a = ("p", "q");\n$v = "axb";\n$v =~ s/x/@a/;\nsay $v;\n$v = "a";\n$v =~ s/a/\\U$v\\E!/;\nsay $v;\nmy $p = "path/to/file";\n(my $w = $p) =~ s{/}{\\\\}g;\nsay $w;\nmy $q = "a+b";\n$q =~ s/\\+/ + /;\nsay $q;\nmy $h = "x";\n$h =~ s/x/#/;\nsay $h;\n')
t('subst-delimiters', 'same', 'T901, D227: / or two parts in brackets, blanks and a new line between.',
  V + 'my $s = "x";\n$s =~ s{x} {y};\nsay $s;\n$s =~ s{y}\n  {z};\nsay $s;\n$s =~ s(z)[a];\nsay $s;\n$s =~ s<a><bb>g;\nsay $s;\n$s =~ s[b]{c};\nsay $s;\n')
t('subst-utf8', 'same', 'D24: strings past ASCII go character by character; a count is of matches.',
  U + 'my $s = "café olé";\n$s =~ s/é/e/g;\nsay $s;\nmy $t = "日本語";\n$t =~ s/(本)/[$1]/;\nsay $t;\nmy $u = "aé";\nmy $n = $u =~ s/./x/g;\nsay "$u $n";\nmy $v = "x";\n$v =~ s/x/→/;\nsay $v, length($v);\nmy $w = "aéb";\n$w =~ s/(.)/<$1>/g;\nsay $w;\nmy $x = "naïve";\n$x =~ s/(\\w+)/\\u$1/;\nsay $x;\nmy $y = "éaé";\n$y =~ s/a/bb/;\nsay $y, " ", length($y);\nmy $z = "aé";\n$z =~ s/a/b/;\nsay $z, " ", length($z), " ", index($z, "é");\n')
t('subst-programs', 'same', 'D352 to D355: the lines a Perl programmer writes: a template, trimming, words capitalised, a CSV line, counting.',
  V + 'my %kv;\nfor my $pair (split /;/, "x=1;y=2") {\n    my ($k, $v) = split /=/, $pair;\n    $kv{$k} = $v;\n}\nmy $tmpl = "x is {x}, y is {y}";\n$tmpl =~ s/\\{(\\w+)\\}/$kv{$1}/g;\nsay $tmpl;\nmy @lines = ("  a b  ", "c   ");\nfor my $l (@lines) {\n    (my $t = $l) =~ s/^\\s+|\\s+$//g;\n    say "[$t]";\n}\nmy $title = "the quick brown fox";\n$title =~ s/\\b(\\w)/\\U$1/g;\nsay $title;\nmy $csv = \'a, "b",c ,  d\';\n(my $clean = $csv) =~ s/\\s*,\\s*/,/g;\n$clean =~ s/"//g;\nsay $clean;\nmy $text = "one two two three three three";\nmy %count;\n(my $w = $text) =~ s/(\\w+)/$count{$1}++/ge;\nsay join(", ", map { "$_=$count{$_}" } sort keys %count);\nmy $snake = "someVariableName";\n$snake =~ s/([A-Z])/_\\l$1/g;\nsay $snake;\n(my $file = "report.txt") =~ s/\\.txt$/.csv/;\nsay $file;\n')
t('subst-long', 'same', 'D326, D244: a substitution of many matches over a long string, the new string growing as .= grows one; one operation for the step limit; its memory under a cap of 16 MB, the collector run as it would be (a collection at every allocation would take minutes here).',
  V + 'my $s = "a" x 100000;\nmy $n = $s =~ s/a/bb/g;\nsay length($s), " $n";\nmy $t = "ab" x 50000;\n$t =~ s/(a)(b)/$2$1/g;\nsay substr($t, 0, 6), " ", length($t);\nmy $u = "x" x 70000;\n$u =~ s/x/$&/g;\nsay length($u);\nmy $v = join(",", 1 .. 20000);\nmy $c = $v =~ s/(\\d+)/$1 * 2/ge;\nsay $c, " ", substr($v, -11);\n', env='CURLY_GC_STRESS=0 CURLY_GC_POISON=0 CURLY_HEAP_CAP=16777216')
t('divide-after', 'same', 'step 20a, mended by 20c: after a tr, and after an s/// with its /e code, a slash is a division, as it is after any value.',
  V + 'my $s = "aaaa";\nmy $n = $s =~ tr/a// / 2;\nsay $n;\nmy $t = "abab";\nsay $t =~ s/a/x/gr =~ tr/x// / 1;\nmy $e = "a";\nsay $e =~ s/a/4/er / 2;\n')

# ---- faults
t('subst-fault-group-undef', 'fault', 'T898: a group that took no part is undef in the replacement, which a string faults on; perl warns, and puts nothing there.',
  V + 'my $s = "ab";\nsay "before";\n$s =~ s/(a)(x)?b/[$1][$2]/;\nsay $s;\n', out='before\n', fault='undef where a string is wanted', at='$s =~ s/(a)')
t('subst-fault-e-undef', 'fault', 'D353: an /e replacement whose value is undef; perl warns, and puts nothing there.',
  V + 'my $s = "a b";\n$s =~ s/(\\w)/$1 eq "a" ? undef : $1/ge;\nsay $s;\n', fault='undef where a string is wanted', at='$s =~ s/(\\w)')
t('subst-fault-undef', 'fault', 'D48: undef where a string is wanted, on the left of =~; perl warns, and replaces nothing.',
  V + 'say "before";\nmy $u;\n$u =~ s/x/y/;\nsay "after";\n', out='before\n', fault='undef where a string is wanted', at='$u =~')
t('subst-fault-reference', 'fault', 'D112: a reference where a string is wanted, on the left of =~; perl matches its address.',
  V + 'my $r = [1];\n$r =~ s/x/y/;\nsay "after";\n', fault='a reference where a string is wanted', at='$r =~')
t('subst-fault-e-reference', 'fault', 'D112: an /e replacement whose value is a reference; perl puts its address there.',
  V + 'my $s = "x";\n$s =~ s/x/[1]/e;\nsay $s;\n', fault='a reference where a string is wanted', at='$s =~')
t('subst-fault-e-whole', 'fault', 'D36: an /e replacement whose value is a whole Num from 10^15; perl prints it 1e+15 here, and as an integer once it has been used as one.',
  V + 'my $s = "x";\n$s =~ s/x/1e15/e;\nsay $s;\n', fault='a whole float this size prints two ways in perl (add 0 to print the integer)', at='$s =~')
t('subst-fault-icase', 'fault', 'D230: /i on a string with a character past ASCII; perl folds by Unicode\'s tables.',
  U + 'my $s = "café";\n$s =~ s/C/x/i;\nsay $s;\n', fault='a match without regard to case of a string with a character past ASCII', at='$s =~')
t('subst-fault-frozen', 'fault', 'T906, D80: a substitution made in an element of an array a foreach is over; perl\'s loop variable would show it. None when nothing is replaced.',
  V + 'my @a = ("ab", "cd");\nfor my $v (@a) {\n    $a[1] =~ s/x/X/;\n    say $v;\n}\nfor my $v (@a) {\n    $a[1] =~ s/c/C/;\n    say $v;\n}\n', out='ab\ncd\n', fault='an array was changed while a foreach is over it', at='$a[1] =~ s/c/')


def write(first):
    n = first
    for name, kind, why, body, out, fault, at, env in T:
        program = (f'# env: {env}\n' if env else '') + (f'# kind: fault\n# {why}\n' if kind == 'fault' else f'# {why}\n') + body
        path = f't/{n}-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        if kind == 'fault':
            line = program.count('\n', 0, program.index(at)) + 1
            open(path + '.expected', 'w', encoding='utf-8').write(f'{out}fault: {fault} at {path}.pl line {line}.\nexit: 1\n')
        n += 1
    return n


if __name__ == '__main__':
    print(write(int(sys.argv[1])) - 1)
