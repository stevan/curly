#!/usr/bin/env python3
# Writes step 20c's refusal tests (s///, D352 to D355, D360, D361, D364)
# from a table written by hand: the program, the text the message points
# at (its column is counted here, from the program's own text), and the
# message. Nothing here asks the compiler. What perl does with each is in
# its comment, from perl 5.42 run plain (`python3
# docs/briefs/step20c-refusals.py --perl` prints each again).
#
#     python3 docs/briefs/step20c-refusals.py 9040
import os
import subprocess
import sys
T = []
def r(name, why, body, at, message, nth=1):
    T.append((name, why, body, at, message, nth))

S = 'my $s = "ab";\n'
DELIM = "s{}...: an s///'s delimiters are '/' and, around each part, a bracket (D227's rule, T901): s/.../.../ or s{{...}}{{...}}"
GROUP_PAST = '${} in a replacement, and the pattern has {}: perl gives undef, and warns (T898, D352)'
SUBSCRIPT = "'{0}' hard after {1} in a replacement: perl reads an element of its own {2} there, or goes through {1} as a reference (T931, D352); write {1}\\{0}{3}"
READ_ONLY = '{} is read-only: perl dies, "Modification of a read-only value attempted" (T934, D352); take the value into a my first'
NO_PLACE = 'what stands left of \'=~\' is no place, and this s/// changes what it is given: perl does not compile it, "Can\'t modify" (D354); /r gives the new string, s/.../.../r'
PATTERN_IN_E = 'a {} in an /e replacement: perl sets $1 and its kin from it for the rest of the replacement (T899, D353); work it out before, into a my'
NO_PATTERN_OP = 'a {} in an /e replacement: its one expression holds no pattern operator of its own (D353, D364); work it out before, into a my'
SILENT = 'this statement only has a value, and nothing is done with it: perl is silent of {} (D361){}'
MY_HERE = 'my ${} here: a my begins a statement or a for, or stands in the test of an if or a while, where it is always reached'
WHILE = '; for 1 while COND; write while (COND) { }'

# ---- the delimiters and the parts (T901, T937, D227)
r('bar', 'perl takes | for the delimiter.', S + '$s =~ s|a|b|;', 's|', DELIM.format('|'))
r('quote', 'perl takes \' for the delimiter, and interpolates nothing (T901).', S + "$s =~ s'a'b';", "s'", DELIM.format("'"))
r('bracket-then-slash', 'perl takes /b/ for the replacement after a bracketed pattern.', S + '$s =~ s{a}/b/;', '/b/', "an s/// whose pattern is in brackets takes its replacement in brackets too: s{...}{...} (D227's rule)")
r('hash-between', 'perl takes the # hard after the pattern for the replacement\'s delimiter (T937).', S + '$s =~ s{a}#X#;\nsay $s;', '#X#', "a '#' between the two parts of an s///: perl takes it for the replacement's delimiter when it is hard against the pattern, and for a comment after a blank (T937); write the replacement in brackets")
r('blank-after-s', 'perl skips the blank and takes { for the delimiter.', S + '$s =~ s {a}{b};', 's {', 'a blank between s and its parts: perl takes it; write the delimiter hard against the s, s/.../.../')
r('empty-pattern', 'perl matches the last pattern that matched (T66).', S + '$s =~ s//x/;', '/x/', 'the empty pattern: perl matches the last pattern that matched (T66)')
# ---- the flags
r('ee', 'perl works the replacement out and runs what it gives as code (D20).', S + 'my $c = \'"x"\';\n$s =~ s/a/$c/ee;', 'ee;', '/ee: perl works the replacement out, and then runs what it gives as code, a string eval, which is cut (D20, D353)')
r('rr', 'perl takes /rr for /r.', S + 'my $t = $s =~ s/a/b/rr;', 'rr;', '/r given twice')
r('gg', 'perl takes /gg for /g.', S + '$s =~ s/a/b/gg;', 'gg;', '/g given twice')
r('unknown-flag', 'perl does not compile it: Unknown regexp modifier "/q".', S + '$s =~ s/a/b/q;', 'q;', "'q' after a pattern is no flag of perl's: perl does not compile it")
# ---- the place (D354, D355)
r('constant', "perl does not compile it: Can't modify constant item in substitution (s///).", 'my $n = "abc" =~ s/a/b/;', 's/a', NO_PLACE)
r('call', "perl does not compile it: Can't modify non-lvalue subroutine call.", 'sub f () {\n    return "abc";\n}\nmy $n = f() =~ s/a/b/;', 's/a', NO_PLACE)
r('substr', 'perl changes $s through substr (D254).', S + 'substr($s, 0, 1) =~ s/a/b/;', 's/a', NO_PLACE)
r('assign-element', 'perl works the element out for the .= and changes it.', 'my @a = ("ab");\n($a[0] .= "x") =~ s/a/b/;', '.=', 'an assignment .= to an element, in brackets before an s/// that changes it: make the assignment a statement of its own first')
r('not-match', "perl makes the change and turns its count round (T935).", S + 'say $s !~ s/a/X/ ? "t" : "f";', '!~', "'!~' with s///: perl makes the change and gives the opposite of its count, or with /r does not compile it (T935, D355); write !(... =~ s/.../.../)")
r('not-match-r', "perl does not compile it: Using !~ with s///r doesn't make sense (T935).", S + 'say $s !~ s/a/X/r;', '!~', "'!~' with s///: perl makes the change and gives the opposite of its count, or with /r does not compile it (T935, D355); write !(... =~ s/.../.../)")
r('power', 'perl raises the s/// of $_, which binds tighter (T918).', S + 'say $s =~ s/a/b/ ** 2;', '**', "'**' after the s/// of '=~': it binds tighter, so perl works the s/// on $_ and raises that (T918, T561); bracket it, (... =~ s/.../.../) ** ...")
r('copy-alone', 'perl warns: Useless use of non-destructive substitution (s///r) in void context (T921).', S + '$s =~ s/a/X/r;', '$s =~ s/a/X/r', 'this s///r makes a new string, and nothing is done with it: perl warns that it is useless (T921)')
r('copy-alone-assigned', 'perl warns of it after an assignment too, as it does not of a tr///r there (D362).', S + '(my $w = $s) =~ s/a/b/r;', '(my $w', 'this s///r makes a new string, and nothing is done with it: perl warns that it is useless (T921)')
r('topic', "perl changes the list's own element (D360).", 'my @a = ("abc");\nfor (@a) {\n    s/a/b/;\n}', 's/a', "$_ is read-only: in perl, changing it changes the list's own element; take the value into a my, or make a new string, s/.../.../r")
r('loop-variable', "perl changes the list's own element (D360).", 'my @a = ("abc");\nfor my $v (@a) {\n    $v =~ s/a/b/;\n}', 's/a', "$v is its loop's variable, and read-only: in perl, changing it changes the list's own element; take the value into a my, or make a new string, s/.../.../r")
r('my-in-value', 'perl takes it; a my begins a statement here (D362).', S + 'my $c = (my $u = $s) =~ s/a/b/;', 'my $u', MY_HERE.format('u'))
# ---- D76: what perl reads late
r('read-late-list', 'perl reads $x after the change: b1 (T905).', 'my $x = "a";\nsay $x, ($x =~ s/a/b/);', 's/a', "a later part of say's list can change $x, which an earlier part names: perl reads it after the change; take the value into a my first")
r('read-late-concat', 'perl reads $x after the change: b1.', 'my $x = "a";\nmy $y = $x . ($x =~ s/a/b/);', 's/a', 'a later piece of a concatenation changes $x, which an earlier piece reads: perl joins the pieces as one operation and reads each late; make the change a statement of its own')
# ---- the replacement's groups (D352)
r('group-past', 'perl gives undef, and warns (T898).', S + '$s =~ s/(a)/[$2]/;', '$2', GROUP_PAST.format(2, 'one group'))
r('group-none', 'perl gives undef, and warns (T898).', S + '$s =~ s/a/[$1]/;', '$1', GROUP_PAST.format(1, 'no group'))
r('group-ten', 'perl gives undef, and warns (T898).', S + '$s =~ s/(a)/$10/;', '$10', '$10 in a replacement: of the groups, $1 to $9 are in the language (D352)')
r('group-zero', "perl puts the program's name there (T932).", S + '$s =~ s/(a)/[$0]/;', '$0', "$0 in a replacement: perl reads the program's name there, not the match (T932); $& is the whole match")
r('group-zero-braced', "perl puts the program's name there (T932).", S + '$s =~ s/(a)/[${0}]/;', '${0}', "${0} in a replacement: perl reads the program's name there, not the match (T932); $& is the whole match")
r('group-leading-zero', "perl does not compile it: Numeric variables with more than one digit may not start with '0'.", S + '$s =~ s/(a)/$01/;', '$01', '$01 in a replacement: perl reads no such variable, and does not compile it')
r('backslash-digit', 'perl reads \\2 as $2, and warns: \\2 better written as $2 (T933).', S + '$s =~ s/(a)(b)/[\\2\\1]/;', '\\2', '\\2 in a replacement: perl reads it as $2, and warns that it is better written so (T933, D352); write $2')
r('group-element', 'perl reads an element of @1, undef, and warns (T931).', S + '$s =~ s/(a)/[$1[0]]/;', '[0]]', SUBSCRIPT.format('[', '$1', '@1', ', or ${1}['))
r('group-key', 'perl reads an element of %1, undef, and warns (T931).', S + '$s =~ s/(a)/[$1{k}]/;', '{k}]', SUBSCRIPT.format('{', '$1', '%1', ', or ${1}{'))
r('match-element', 'perl reads an element of @&, undef, and warns (T931).', S + '$s =~ s/(a)/[$&[0]]/;', '[0]]', SUBSCRIPT.format('[', '$&', '@&', ''))
r('group-arrow', 'perl goes through $1 as a reference, and dies under strict refs.', S + '$s =~ s/(a)/[$1->[0]]/;', '->[', SUBSCRIPT.format('->[', '$1', '@1', ', or ${1}->['))
r('prematch', 'perl puts the text before the match there.', S + '$s =~ s/b/[$`]/;', '$`', '$` in a replacement: of what a match sets, $1 to $9 and $& are in a replacement, and nothing else (D352, D228)')
r('bracket-backslash', 'perl takes the backslash away first, and reads $h{k} (T929).', 'my %h = (k => "V");\nmy $h = "S";\nmy $s = "a";\n$s =~ s{a}{$h\\{k\\}};', '\\{k', "a backslash before '{' in a replacement between those brackets: perl takes it away before it reads the variables, so that what follows can go on with one (T929, D352); write the replacement between other brackets, or between slashes")
# ---- /e (D353)
r('e-empty', 'perl takes it for undef, and warns.', S + '$s =~ s/a//e;', '/e;', 'an /e replacement with nothing in it: perl takes it for undef, and warns (D353)')
r('e-statements', 'perl keeps the last statement\'s value, in silence here.', S + '$s =~ s/(a)/1; 2/e;', '; 2', "a ';' in an /e replacement: it is one expression here (D353), and perl keeps the last statement's value; work the rest out before, into a my")
r('e-comma', 'perl keeps the last value, in silence here.', S + '$s =~ s/(a)/1, 2/e;', ', 2', 'a comma in an /e replacement: it is one expression here (D353), and perl keeps the last value; work the rest out before, into a my')
r('e-my', 'perl takes the declaration, and its value.', S + '$s =~ s/(a)/my $q = 1/e;', 'my $q', MY_HERE.format('q'))
r('e-sub', 'perl makes a sub that reads $1 when it is called (T926).', 'my @f;\nmy $s = "ab";\n$s =~ s{(.)}{push(@f, sub { $1 }) ? "x" : "y"}ge;', 'sub {', 'a sub made in an /e replacement: it reads $1 when it is called, from whatever match is current then (T926, D352); work it out before, into a my')
r('e-match', 'perl sets $1 from the match for the rest of the replacement (T899).', S + '$s =~ s/(a)/ "x" =~ m{(x)} ? $1 : 0 /e;', '=~ m{', PATTERN_IN_E.format('match'))
r('e-subst', 'perl sets $1 from the s/// for the rest of the replacement (T899).', S + '$s =~ s/(a)/ "x" =~ s{(x)}{y}r . $1 /e;', 's{(x)', PATTERN_IN_E.format('s///').replace('a s///', 'an s///'))
r('e-subst-e', 'perl reads the inner s///e as code of its own, and sets $1 from it (T899).', S + '$s =~ s{(a)}{ "x" =~ s/x/1/er }e;', 's/x/1', PATTERN_IN_E.format('s///').replace('a s///', 'an s///'))
r('e-split', 'perl leaves $1 as it was; D353 keeps a split out of the replacement.', S + '$s =~ s/(a)/ join("", split(m{,}, "p,q")) /e;', 'split', NO_PATTERN_OP.format('split'))
r('e-tr', 'perl leaves $1 as it was; D353 keeps a tr out of the replacement.', S + '$s =~ s/(b)/$s =~ tr{a-z}{A-Z}r/e;', 'tr{', NO_PATTERN_OP.format('tr'))
r('e-changes-place', 'perl stores the new string over the change: qaa (T900).', 'my $s = "aaa";\n$s =~ s/a/($s = "q")/e;', '= "q"', 'this replacement can change $s, which the s/// is given: perl stores its new string at the end, over the change (T900, D353); work it out before, into a my')
r('e-assign-group', 'perl dies: Modification of a read-only value attempted (T934).', S + '$s =~ s/(a)/$1 = "x"/e;', '= "x"', READ_ONLY.format('$1'))
r('e-append-group', 'perl dies: Modification of a read-only value attempted (T934).', S + '$s =~ s/(a)/$1 .= "x"/e;', '.= "x"', READ_ONLY.format('$1'))
r('e-step-group', 'perl dies: Modification of a read-only value attempted (T934).', S + '$s =~ s/(a)/++$&/e;', '++$&', READ_ONLY.format('$&'))
r('e-backslash-delimiter', 'perl takes the backslash away before it reads the code: a/b (T930).', 'my $s = "x";\n$s =~ s/x/\'\\/\'/e;', '\\/', "a backslash before '/' in an /e replacement: perl takes it away before it reads the code, and keeps every other (T930, D353); write the code without it, or between other delimiters")
r('e-runs-past', "perl finds the end by counting brackets, and dies: Can't find string terminator (T936).", 'my $s = "x";\n$s =~ s{x}{ "a }e;\nsay "b";', ' "a }', 'what stands in this /e replacement runs on past its closing delimiter: perl finds where the replacement ends first, counting brackets in the raw text, and then reads the code between (T936, D353)')
r('e-heredoc', 'perl reads the body from the lines after the s///.', 'my $s = "a";\n$s =~ s/a/<<END/e;\nx\nEND', '<<END', 'a heredoc in an /e replacement: perl reads its body from the lines after the replacement; work it out before, into a my')
# ---- D361: the words of a statement that only has a value
r('one-while', 'perl is silent of it: the commify idiom (T938).', 'my $n = 1234567;\n1 while $n =~ s/^(\\d+)(\\d{3})/$1,$2/;', '1 while', SILENT.format('the constants 0 and 1 there', WHILE))
r('zero-alone', 'perl is silent of the constant 0 alone.', '0;', '0;', SILENT.format('the constants 0 and 1 there', ''))
r('match-alone', 'perl is silent of a match alone (T938).', 'my $s = "x";\n$s =~ /x/;', '$s =~ /x/', SILENT.format('a match there', ''))
r('undef-alone', 'perl is silent of undef alone.', 'undef;', 'undef;', SILENT.format('it', ''))
r('e-group-step-after', 'perl dies: Modification of a read-only value attempted (T934).', S + '$s =~ s/(a)/$1++/e;', '++/e', READ_ONLY.format('$1'))


def write(first, table=None):
    n = first
    for name, why, body, at, message, nth in (T if table is None else table):
        program = f'# kind: refused\n# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-subst-ref-{name}'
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
