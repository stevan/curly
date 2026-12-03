#!/usr/bin/env python3
# Writes step 20a's golden tests (tr, D351 to D361) from a table written by
# hand. A `same` test's .expected is perl's (`make oracle`); a `fault`
# test's is worked out here, from what the program prints before the fault
# and the line the fault names. Nothing here asks the compiler. What perl
# does with each is from the probes of 2026-12-03 (TRAPS T891 to T938,
# briefs/claims20.py).
#
#     python3 docs/briefs/step20a-tests.py 8800
import sys

T = []
def t(name, kind, why, body, out='', fault=None, at=None):
    T.append((name, kind, why, body, out, fault, at))

V = 'use v5.42;\n'
U = 'use v5.42;\nuse utf8;\nuse open ":std", ":encoding(UTF-8)";\n'

# ---- what a tr does (D358)
t('tr-basic', 'same', 'D358: a range to a range, a short replacement repeated, /d, /s, an empty replacement that counts; y the same; the count of each.',
  V + 'my $s = "hello";\nmy $n = ($s =~ tr/a-y/b-z/);\nsay "$s $n";\n$s = "abc";\n$n = ($s =~ tr/abc/c/);\nsay "$s $n";\n$s = "abcd";\n$s =~ tr/a-d/AB/;\nsay $s;\n$s = "abcd";\n$s =~ tr/a-d/AB/d;\nsay $s;\n$s = "a  b   c";\n$s =~ tr/ //s;\nsay $s;\n$s = "aabbcc";\n$s =~ tr/a-c//s;\nsay $s;\n$s = "abcabc";\n$n = ($s =~ tr/a//);\nsay "$n $s";\n$s = "xyz";\n$s =~ y/x-z/X-Z/;\nsay $s;\n')
t('tr-delimiters', 'same', 'D358: the lists in brackets, any two of the four, blanks and a newline between; a backslash before the delimiter.',
  V + 'my $s = "abc";\n$s =~ tr{a-c}{A-C};\nsay $s;\n$s = "abc";\n$s =~ tr[a-c] [A-C];\nsay $s;\n$s = "abc";\n$s =~ tr(a-c)\n    <x-z>;\nsay $s;\n$s = "a/b";\n$s =~ tr/\\//|/;\nsay $s;\n$s = "a}b";\n$s =~ tr{\\}}{)};\nsay $s;\n$s = "a{b}c";\n$s =~ tr{{}}{()};\nsay $s;\n')
t('tr-escapes', 'same', 'D358: the escapes a string has for characters, in either list, and a backslash before punctuation or a blank.',
  V + 'my $s = "a\\tb\\nc";\n$s =~ tr/\\t\\n/ |/;\nsay $s;\n$s = "abc";\n$s =~ tr/\\x61\\x{62}\\143/XYZ/;\nsay $s;\n$s = "a.b,c d";\n$s =~ tr/\\.\\,\\ /-/;\nsay $s;\n$s = "a\\\\b";\n$s =~ tr/\\\\/\\//;\nsay $s;\n$s = "ABC";\n$s =~ tr/\\N{U+41}-\\N{U+43}/\\o{141}-\\o{143}/;\nsay $s;\n$s = "a\\x00b";\n$s =~ tr/\\0/0/;\nsay $s;\n')
t('tr-hyphen', 'same', 'T917, T907: a - first or last is itself, a \\- or \\x2d too, and only a - written as itself makes a range; a range ending in -.',
  V + 'my $s = "a-b";\nmy $n = ($s =~ tr/-//);\nsay $n;\n$s = "a-b";\n$s =~ tr/a-/x/;\nsay $s;\n$s = "a-b";\n$s =~ tr/-a/xy/;\nsay $s;\n$s = "b-z";\n$s =~ tr/a\\-z/X/;\nsay $s;\n$s = "b-z";\n$s =~ tr/a\\x2dz/X/;\nsay $s;\n$s = "-.a.";\n$n = ($s =~ tr/--a//);\nsay $n;\n$s = "!,-";\n$n = ($s =~ tr/!--//);\nsay $n;\n')
t('tr-first-wins', 'same', 'T907: a character given twice takes its first place; a short replacement repeats its last.',
  V + 'my $s = "abc";\n$s =~ tr/a-cb/xyzw/;\nsay $s;\n$s = "aa";\n$s =~ tr/aa/xy/;\nsay $s;\n$s = "abcde";\n$s =~ tr/a-e/12/;\nsay $s;\n$s = "abcabc";\n$s =~ tr/abc/x/;\nsay $s;\n')
t('tr-complement', 'same', 'T903: under /c the table takes what the search list does not hold: one character for them all, deleted, squeezed, or counted.',
  V + 'my $s = "a1!b";\n$s =~ tr/a-z/_/c;\nsay $s;\n$s = "a12b";\n$s =~ tr/a-z/_/cs;\nsay $s;\n$s = "a1b2";\n$s =~ tr/a-zA-Z//cd;\nsay $s;\n$s = "a--b..c";\n$s =~ tr/a-z//cs;\nsay $s;\n$s = "abc12";\nmy $n = ($s =~ tr/a-c//c);\nsay $n;\n')
t('tr-squeeze-delete', 'same', 'T925, T922: under /s a character /d deletes does not end a run, and one the table does not take does; under /d an empty replacement deletes.',
  V + 'my $s = "aba";\n$s =~ tr/ab/x/ds;\nsay $s;\n$s = "aqa";\n$s =~ tr/ab/x/ds;\nsay $s;\n$s = "abab";\n$s =~ tr/ab/xx/s;\nsay $s;\n$s = "aa a";\n$s =~ tr/a/x/s;\nsay $s;\n$s = "abcabc";\nmy $n = ($s =~ tr/a//d);\nsay "$n $s";\n$s = "abcabc";\n$n = ($s =~ tr/abc//d);\nsay "$n [$s]";\n$s = "abc";\n$n = ($s =~ tr///d);\nsay "$n $s";\n$s = "aabb";\n$n = ($s =~ tr/a//s);\nsay "$n $s";\n')
t('tr-values', 'same', 'T896, D359: a tr is worth how many characters it took, an Int, 0 for none; one value where a list is wanted; from a sub, in a test.',
  V + 'my $s = "abc";\nsay "[" . ($s =~ tr/x//) . "]";\nmy @l = ($s =~ tr/a/z/);\nsay scalar(@l), " $l[0] $s";\nsub vowels ($w) {\n    return $w =~ tr/aeiou//;\n}\nsay vowels("education");\nif ($s =~ tr/z//) {\n    say "has a z";\n}\nsay(($s =~ tr/q//) ? "q" : "no q");\nmy @n = map { $_ =~ tr/a-z// } ("ab", "c", "");\nsay "@n";\nmy $total = 0;\n$total += ($_ =~ tr/,//) for ("a,b", "c,d,e");\nsay $total;\n')
t('tr-count-values', 'same', 'T904, D354: a count reads any value, a constant, an expression, a number, $_.',
  V + 'say "abcabc" =~ tr/a//;\nsay "abc" . "aaa" =~ tr/a//;\nsay 112131 =~ tr/1//;\nsay 3.25 =~ tr/0-9//;\nmy @w = grep { $_ =~ tr/a// } ("ab", "cd", "aa");\nsay "@w";\nfor ("x,y,z") {\n    say tr/,//;\n}\nmy $empty = "";\nsay $empty =~ tr/a//;\nsay "abc" =~ tr///;\n')
t('tr-copy', 'same', 'D358, T911: /r makes a new string, a string even when nothing changed, and leaves its subject; from a constant, a number; one after another.',
  V + 'my $s = "abc";\nmy $r = $s =~ tr/a-c/A-C/r;\nsay "$s $r";\nsay "abcabc" =~ tr/a/b/r;\nmy $x = 1/3;\nmy $y = $x =~ tr/z/y/r;\nsay $x * 3, " ", $y * 3;\nmy $c = "Cats";\nsay $c =~ tr/C/R/r =~ tr/t/p/r;\nmy @u = map { tr/a-z/A-Z/r } ("ab", "cd");\nsay "@u";\nsay "aabb" =~ tr/a//sr;\n')
t('tr-store-number', 'same', 'T911: a tr that is not a count makes its place a string, changed or not; a count and a copy leave it as it is.',
  V + 'my $x = 1/3;\n$x =~ tr/z/y/;\nsay $x * 3;\nmy $d = 1/3;\n$d =~ tr/z//d;\nsay $d * 3;\nmy $c = 1/3;\nmy $n = ($c =~ tr/3//);\nsay $c * 3, " $n";\nmy $r = 1/3;\nmy $k = $r =~ tr/3/4/r;\nsay $r * 3, " $k";\nmy $m = 121;\n$m =~ tr/1/9/;\nsay $m + 1;\n')
t('tr-places', 'same', 'D354: an element, a hash element, through references, the scalar through a reference, a captured variable.',
  V + 'my @a = ("ab", "cd");\nmy $n = ($a[1] =~ tr/c/z/);\nsay "@a $n";\nmy %h = (k => "xyz");\n$h{k} =~ tr/xyz/XYZ/;\nsay $h{k};\nmy $d = {k => ["abc"], h => {x => "q"}};\n$d->{k}[0] =~ tr{a-c}{A-C};\n$d->{h}{x} =~ tr/q/Q/;\nsay "$d->{k}[0] $d->{h}{x}";\nmy $s = "low";\nmy $r = \\$s;\n$$r =~ tr/a-z/A-Z/;\nsay $s;\n$r->$* =~ tr/A-Z/a-z/;\nsay $s;\nmy $w = "word";\nmy $up = sub () {\n    return $w =~ tr/a-z/A-Z/;\n};\nsay $up->(), " $w";\n')
t('tr-assigned', 'same', 'D354: a bracketed assignment, to a my, a variable, with an assigning operator, and to an element with =.',
  V + 'my $s = "hello";\n(my $t = $s) =~ tr/a-z/A-Z/;\nsay "$s $t";\nmy $u;\n($u = $s) =~ tr/l/L/;\nsay $u;\n($u .= "!") =~ tr/!/?/;\nsay $u;\nmy @a = (0);\n($a[0] = "abc") =~ tr/a/z/;\nsay "@a";\nmy %h;\n($h{k} = "xy") =~ tr/x/X/;\nsay $h{k};\n')
t('tr-place-once', 'same', 'T928: the place is worked out once, before the tr: its index and the calls in it.',
  V + 'my @a = ("a", "a");\nmy $i = 0;\n$a[$i++] =~ tr/a/b/;\nsay "@a $i";\nmy $calls = 0;\nsub at () {\n    $calls++;\n    return 1;\n}\nmy @b = ("x", "x");\n$b[at()] =~ tr/x/y/;\nsay "@b $calls";\nmy %h = (a => "q");\nmy $k = "a";\n$h{$k} =~ tr/q/Q/;\nsay $h{a};\n')
t('tr-order', 'same', 'T905, D355: a change in an earlier part, read in a later one, agrees; a string made where it stands is made before.',
  V + 'my $s = "a";\nmy $n = ($s =~ tr/a/b/) . $s;\nsay $n;\n$s = "a";\nmy $m = "$s" . ($s =~ tr/a/c/);\nsay $m;\nmy @a = ("ab");\nfor my $i (0 .. $#a) {\n    $a[$i] =~ tr/a/z/;\n}\nsay "@a";\n')
t('tr-wide', 'same', 'D358, D24: characters past ASCII, each one character; a table that stays on one side of U+0100.',
  U + 'my $s = "àéî";\n$s =~ tr/àéî/aei/;\nsay $s;\nmy $g = "αβγ";\n$g =~ tr/α-ω/Α-Ω/;\nsay $g;\nmy $e = "a😀b😀";\nmy $n = ($e =~ tr/😀//);\nsay $n;\n$e =~ tr/😀/\\x{1F642}/;\nsay $e;\nmy $m = "a\\x{100}b";\n$m =~ tr/\\x{100}-\\x{102}/X/;\nsay $m;\nmy $c = "naïve café";\n$c =~ tr/\\x00-\\x7f//cd;\nsay $c;\nmy $k = "ab";\n$k =~ tr/\\x00-\\x7f/\\x{FFFD}/c;\nsay $k;\n')
t('tr-loop', 'same', 'D355: a tr changes a variable in a loop, in a while test, as a part of a for.',
  V + 'my $s = "aaa";\nmy $steps = 0;\nwhile ($s =~ tr/a/b/) {\n    $steps++;\n}\nsay "$steps $s";\nmy $t = "abc";\nfor (my $i = 0; $i < 2; $t =~ tr/a-c/b-d/) {\n    $i++;\n}\nsay $t;\nmy @w = ("ab", "cd");\nmy @u;\nfor my $w (@w) {\n    (my $c = $w) =~ tr/a-z/A-Z/;\n    push @u, $c;\n}\nsay "@u";\n')

# ---- faults
t('tr-fault-undef', 'fault', 'D48: undef where a string is wanted, as a tr reads its value; perl warns and goes on with the empty string.',
  V + 'say "before";\nmy $u;\nmy $n = ($u =~ tr/a//);\nsay $n;\n', out='before\n', fault='undef where a string is wanted', at='my $n')
t('tr-fault-reference', 'fault', 'D112: a reference where a string is wanted; perl prints an address.',
  V + 'my $r = [1];\nmy $n = ($r =~ tr/A//);\nsay $n;\n', fault='a reference where a string is wanted', at='my $n')
t('tr-fault-frozen', 'fault', 'D80, T906: a tr that changes an element of the array a foreach is over; perl\'s loop variable would show it.',
  V + 'my @a = ("x", "y");\nfor my $v (@a) {\n    $a[0] =~ tr/x/z/;\n    say $v;\n}\n', fault='an array was changed while a foreach is over it', at='$a[0] =~')
t('tr-fault-frozen-unchanged', 'fault', 'T911: a tr that changes nothing still makes the place a string, which perl\'s loop variable shows: 0.999999999999999.',
  V + 'my @a = (1/3);\nfor my $v (@a) {\n    $a[0] =~ tr/z/y/;\n    say $v * 3;\n}\n', fault='an array was changed while a foreach is over it', at='$a[0] =~')
t('tr-fault-frozen-hash', 'fault', 'D80: a tr that changes an element of a hash a foreach is over by its values.',
  V + 'my %h = (k => "a");\nfor my $v (values %h) {\n    $h{k} =~ tr/a/b/;\n}\n', fault='a hash was changed while a foreach is over it', at='$h{k} =~')
t('tr-fault-big-number', 'fault', 'D36: a whole float from 10^15 prints two ways in perl, by what it was used as; perl counts "1e+15" here.',
  V + 'my $x = 1e15;\nmy $n = ($x =~ tr/1//);\nsay $n;\n', fault='a whole float this size prints two ways in perl (add 0 to print the integer)', at='my $n')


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
