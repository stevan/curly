#!/usr/bin/env python3
# Writes step 20a's refusal tests (tr, D351 to D361) from a table written
# by hand: the program, the text the message points at (its column is
# counted here, from the program's own text), and the message. Nothing
# here asks the compiler. What perl does with each is in its comment, from
# perl 5.42 run plain (`python3 docs/briefs/step20a-refusals.py --perl`
# prints each again).
#
#     python3 docs/briefs/step20a-refusals.py 8840
import os
import subprocess
import sys
T = []
def r(name, why, body, at, message, nth=1):
    T.append((name, why, body, at, message, nth))

S = 'my $s = "ab";\n'
RO_LOOP = "$x is its loop's variable, and read-only: in perl, changing it changes the list's own element; take the value into a my, or make a new string, tr/.../.../r"
RO_TOPIC = "$_ is read-only: in perl, changing it changes the list's own element; take the value into a my, or make a new string, tr/.../.../r"
NO_PLACE = "what stands left of '=~' is no place, and this tr changes what it is given: perl does not compile it, \"Can't modify\" (D354); /r gives the new string, tr/.../.../r"

# ---- what it is given (D354, D360)
r('loop-variable', "perl changes the array's element: 'bb'.", 'my @a = ("ab");\nfor my $x (@a) {\n    $x =~ tr/a/b/;\n}', 'tr/', RO_LOOP)
r('topic-in-a-loop', "perl changes the array's element (T906).", 'my @a = ("ab");\nfor (@a) {\n    tr/a/b/;\n}', 'tr/', RO_TOPIC)
r('topic-in-a-map', "perl changes the list's elements, and gives the counts.", 'my @a = ("ab");\nmy @n = map { tr/a/b/ } @a;', 'tr/', RO_TOPIC)
r('topic-modifier', "perl changes each element.", 'my @a = ("ab");\ntr/a/b/ for @a;', 'tr/', RO_TOPIC)
r('constant', "perl does not compile it: Can't modify constant item in transliteration (tr///) (T904).", 'say "abc" =~ tr/a/b/;', 'tr/', NO_PLACE)
r('call', "perl does not compile it: Can't modify non-lvalue subroutine call.", 'sub f () {\n    return "ab";\n}\nsay f() =~ tr/a/b/;', 'tr/', NO_PLACE)
r('expression', "perl does not compile it: Can't modify concatenation.", S + 'say $s . "c" =~ tr/a/b/;', 'tr/', NO_PLACE)
r('copy-on-the-left', "perl does not compile it: Can't modify transliteration (tr///).", S + 'my $n = ($s =~ tr/a/b/r =~ tr/b/c/);', 'tr/b/c/', NO_PLACE)
r('assigned-element-op', "perl appends, then changes the element.", 'my @a = ("a");\n($a[0] .= "b") =~ tr/a/z/;', '.=', "an assignment .= to an element, in brackets before a tr that changes it: make the assignment a statement of its own first")
# ---- where it stands (D355, D361)
r('not-match', "perl makes the change and gives the opposite of its count: '' and 'bb' (T935).", S + 'my $r = $s !~ tr/a/b/;', '!~', "'!~' with tr: perl makes the change and gives the opposite of its count, or with /r does not compile it (T935); write !(... =~ tr/.../.../)")
r('not-match-copy', "perl does not compile it: Using !~ with tr///r doesn't make sense (T935).", S + 'say $s !~ tr/a/b/r;', '!~', "'!~' with tr: perl makes the change and gives the opposite of its count, or with /r does not compile it (T935); write !(... =~ tr/.../.../)")
r('power', "perl counts in $_, raises it, and matches $s against that as a pattern (T918).", 'for ("aa") {\n    my $s = "x4";\n    say $s =~ tr/a// ** 2 ? "y" : "n";\n}', '**', "'**' after the tr of '=~': it binds tighter, so perl works the tr on $_ and raises that (T918, T561); bracket it, (... =~ tr/.../.../) ** ...")
r('copy-alone', "perl warns: Useless use of non-destructive transliteration (tr///r) in void context (T921).", S + '$s =~ tr/a/b/r;', '$s =~', 'this tr///r makes a new string, and nothing is done with it: perl warns that it is useless (T921)')
r('count-alone', "perl runs it, in silence.", S + '$s =~ tr/a//;', '$s =~', 'this tr counts and changes nothing, and nothing is done with its count')
r('copy-after-assignment', "perl runs it, in silence: the assignment is what it does (the census: son-audit/y/yl32.pl).", S + '(my $w = $s) =~ tr/a/x/r;', '(my', 'this tr///r makes a new string, and nothing is done with it: perl is silent of it after an assignment; write the assignment as a statement of its own')
r('later-changes', "perl prints 'b1': it reads $x after the change (T905).", 'my $x = "a";\nsay $x, ($x =~ tr/a/b/);', 'tr/', "a later part of say's list can change $x, which an earlier part names: perl reads it after the change; take the value into a my first")
r('concatenation', "perl prints 'b1' (T905).", 'my $s = "a";\nsay $s . ($s =~ tr/a/b/);', 'tr/', 'a later piece of a concatenation changes $s, which an earlier piece reads: perl joins the pieces as one operation and reads each late; make the change a statement of its own')
r('my-under-modifier', "perl leaves in $t what it last held when the test fails.", S + '(my $t = $s) =~ tr/a/b/ if $s;', 'my $t', 'my under a modifier: when the test fails, perl leaves in the variable what it last held; declare it in a statement of its own')
# ---- the delimiters (D227's rule)
r('hash-delimiter', "perl runs it.", S + '$s =~ tr#a#b#;', 'tr#', "tr#...: a tr's delimiters are '/' and, around each part, a bracket (D227's rule, T901): tr/.../.../ or tr{...}{...}")
r('quote-delimiter', "perl runs it; nothing is interpolated in either case.", S + "$s =~ tr'a'b';", "tr'", "tr'...: a tr's delimiters are '/' and, around each part, a bracket (D227's rule, T901): tr/.../.../ or tr{...}{...}")
r('y-bar-delimiter', "perl runs it.", S + '$s =~ y|a|b|;', 'y|', "y|...: a y's delimiters are '/' and, around each part, a bracket (D227's rule, T901): y/.../.../ or y{...}{...}")
r('bracket-then-slash', "perl runs it: the second part has a delimiter of its own.", S + '$s =~ tr{a}/b/;', '/b/', "a tr whose first part is in brackets takes its second in brackets too: tr{...}{...} (D227's rule)")
r('hash-between', "perl takes the # for the second part's delimiter (T937).", S + '$s =~ tr{a}#b#;', '#b#', "a '#' between the two parts of a tr: perl takes it for the second part's delimiter when it is hard against the first, and for a comment after a blank (T937); write the second part in brackets")
r('comment-between', "perl takes the comment for a comment (T937).", S + '$s =~ tr{a} # c\n{b};', '# c', "a '#' between the two parts of a tr: perl takes it for the second part's delimiter when it is hard against the first, and for a comment after a blank (T937); write the second part in brackets")
r('blank-after-tr', "perl skips the blank and takes the slash for the delimiter.", S + '$s =~ tr /a/b/;', 'tr ', 'a blank between tr and its lists: perl takes it; write the delimiter hard against the tr, tr/.../.../')
r('never-ends', "perl does not compile it: Transliteration replacement not terminated.", S + '$s =~ tr/a/b;', 'tr/', 'a tr that never ends: it begins here')
# ---- the flags
r('flag-unknown', "perl does not compile it: syntax error.", S + '$s =~ tr/a/b/i;', 'i;', "'i' after tr/// is no flag of perl's: perl does not compile it")
r('flag-twice', "perl takes it in silence, as one /d.", S + '$s =~ tr/ab/c/dd;', 'dd', '/d given twice')
# ---- the lists (D358)
r('dollar', "perl takes $ and x for two characters (T902).", S + '$s =~ tr/$x/QX/;', '$x', "'$' in the search list of a tr: tr interpolates nothing, so perl takes it for the character (T902); write \\$ for it")
r('at-sign', "perl takes @ for the character.", S + '$s =~ tr/a/@/;', '@', "'@' in the replacement list of a tr: tr interpolates nothing, so perl takes it for the character (T902); write \\@ for it")
r('unknown-escape', "perl warns: Unrecognized escape \\d passed through, and takes d (T902).", S + '$s =~ tr/\\d/X/;', '\\d', '\\d in the search list of a tr is no escape perl knows there: it warns, and takes the letter (T902)')
r('case-escape', "perl warns: Unrecognized escape \\U passed through, and takes U (T920).", S + '$s =~ tr/\\Ua/X/;', '\\U', '\\U in the search list of a tr: perl knows no case escape there, warns that it passes it through, and takes the letter (T920)')
r('control-escape', "perl takes \\cA for U+0001.", S + '$s =~ tr/\\cA/X/;', '\\c', '\\c in the search list of a tr is no escape perl knows there: it warns, and takes the letter (T902)')
r('octal-cut-short', "perl warns: Non-octal character '8' terminates \\0 early.", S + '$s =~ tr/\\08/X/;', '\\0', '\\08: an octal escape that 8 cuts short, and perl warns: write \\000')
r('hex-one-digit', "perl takes \\xg for U+0000 and g.", S + '$s =~ tr/\\xg/X/;', '\\x', '\\x: \\x takes two hex digits, or any number in braces: \\x0A, \\x{263A}')
r('range-downward', "perl dies: Invalid range \"z-a\" in transliteration operator (T907).", S + '$s =~ tr/z-a//d;', 'z-a', "the range z-a in the search list of a tr runs downward: perl dies, 'Invalid range' (T907)")
r('range-ambiguous', "perl dies: Ambiguous range in transliteration operator (T920).", S + '$s =~ tr/a-c-e/X/;', '-e', "a '-' hard after a range in the search list of a tr, and not last: perl dies, 'Ambiguous range in transliteration operator' (T920); write \\- for the character")
r('replacement-longer', "perl warns: Replacement list is longer than search list (T907).", S + '$s =~ tr/a/xyz/;', 'xyz', 'a replacement list longer than the search list: perl warns, and drops the rest (T907)')
r('empty-search', "perl warns: Replacement list is longer than search list.", S + '$s =~ tr//x/;', 'x/', 'a replacement list longer than the search list: perl warns, and drops the rest (T907)')
r('useless-d', "perl warns: Useless use of /d modifier in transliteration operator (T922).", S + '$s =~ tr/a-c/A-C/d;', 'd;', '/d with a replacement as long as the search list: there is nothing for it to delete, and perl warns (T922)')
r('complement-two', "perl maps by places in the complement: 'aYYb' for 'a1!b' (T903).", S + '$s =~ tr/a-z/XY/c;', 'XY', 'under /c a replacement of more than one character: perl maps each character by its place in the complement of the search list (T903); write one character')
r('complement-delete-one', "perl makes U+0000 '_' and deletes the rest: 'ab' for 'a1!b' (T913).", S + '$s =~ tr/a-z/_/cd;', '_/', 'under /c and /d a replacement: perl makes the first character of the complement the replacement, and deletes the rest (T913); leave the replacement empty to delete them all')
r('wide-by-repeat', "perl 5.42 writes U+0100 over the next character when it holds the string as bytes (T910).", S + '$s =~ tr/\\x{2022}\\x{e9}/\\x{100}/;', '\\x{2022}', "a tr that makes U+00E9, below U+0100, a character past U+00FF: perl 5.42's answer goes by how it holds the string (T910)")
r('wide-direct', "perl answers this one way; refused with the rest (T910).", S + '$s =~ tr/a-c/\\x{100}-\\x{102}/;', 'a-c', "a tr that makes a, below U+0100, a character past U+00FF: perl 5.42's answer goes by how it holds the string (T910)")
r('identity', "perl never makes the place a string (T911).", S + '$s =~ tr/0-9/0-9/;', '0-9/;', "a replacement that makes every character itself: perl leaves the value as it is, where any other tr makes it a string (T911); to count, leave the replacement empty, tr/.../.../ with nothing between the last two")
r('identity-repeated', "perl never makes the place a string: b becomes b (T911).", S + '$s =~ tr/bb/b/;', 'b/;', "a replacement that makes every character itself: perl leaves the value as it is, where any other tr makes it a string (T911); to count, leave the replacement empty, tr/.../.../ with nothing between the last two")
# ---- s/// is 20c's
r('substitution', "perl runs it.", S + '$s =~ s/a/b/;', 's/', 's/// is not in the language yet (step 20c)')


def write(first, table=None):
    n = first
    for name, why, body, at, message, nth in (T if table is None else table):
        program = f'# kind: refused\n# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-tr-ref-{name}'
        open(path + '.pl', 'w', encoding='utf-8').write(program)
        k = program.index('use v5.42;')
        for _ in range(nth):
            k = program.index(at, k + 1)
        line = program.count('\n', 0, k) + 1
        col = len(program[program.rfind('\n', 0, k) + 1:k]) + 1
        open(path + '.expected', 'w', encoding='utf-8').write(f'{path}.pl:{line}:{col}: {message}\nexit: 1\n')
        n += 1
    return n


if __name__ == '__main__':
    if sys.argv[1] == '--perl':
        for name, why, body, at, message, nth in T:
            r_ = subprocess.run([os.environ.get('CURLY_PERL', 'perl'), '-e', 'use v5.42;\n' + body], capture_output=True, text=True, timeout=10)
            print(f'{name}: exit {r_.returncode}; {r_.stdout!r}; {r_.stderr.strip()[:200]!r}')
    else:
        print(write(int(sys.argv[1])) - 1)
