#!/usr/bin/env python3
# Writes step 20b's refusal tests (split, D356, D357, D359) from a table
# written by hand: the program, the text the message points at (its column
# is counted here, from the program's own text), and the message. Nothing
# here asks the compiler. What perl does with each is in its comment, from
# perl 5.42 run plain (`python3 docs/briefs/step20b-refusals.py --perl`
# prints each again).
#
#     python3 docs/briefs/step20b-refusals.py 8940
import os
import subprocess
import sys
T = []
def r(name, why, body, at, message, nth=1):
    T.append((name, why, body, at, message, nth))

S = 'my $s = "a,b";\n'
META = "a string as split's pattern with '{}' in it: perl reads the string as a pattern, where '{}' means something (D356, E24-split-dot); write the pattern, /.../"
WRITTEN = "split's pattern is written out, /.../ or m{...}, or is a string: anything else is a pattern made as the program runs, which is cut (D229, D356)"
FOLDED = "split's limit is made of constants and is not a whole number written out: perl works it out as it compiles, and a 0 gives a split assigned to a list a limit of its own (T916, D357); write the number"
COUNT = "split where one value is wanted, with a pattern that captures: perl's count is not its list's (T912, D359); take the list into an array and count that"

# ---- the pattern (D356)
r('global', "perl warns: Use of /g modifier is meaningless in split.", S + 'my @f = split /,/g, $s;', 'g, $s', "/g on split's pattern: perl warns that it is meaningless there")
r('string-dot', "perl takes . for any character, and gives no fields at all (E24-split-dot).", S + 'my @f = split ".", $s;', '"."', META.format('.', '.'))
r('string-bar', "perl takes | for alternation of nothing with nothing: every character a field.", S + 'my @f = split "|", $s;', '"|"', META.format('|', '|'))
r('string-backslash', "perl reads \\. as the dot itself.", S + 'my @f = split "\\\\.", $s;', '"\\\\."', META.format('\\', '\\'))
r('string-single-quoted-escape', "perl reads the single-quoted \\t as a tab, in the pattern.", S + "my @f = split '\\t', $s;", "'\\t'", META.format('\\', '\\'))
r('string-star', "perl reads a* as a pattern, and splits between characters where there is no a.", S + 'my @f = split "a*", $s;', '"a*"', META.format('*', '*'))
r('variable-pattern', "perl takes the variable's value for a pattern made as the program runs.", S + 'my $sep = ",";\nmy @f = split $sep, $s;', '$sep,', WRITTEN)
r('interpolated-string', "perl takes the string's value for a pattern.", S + 'my $sep = ",";\nmy @f = split "$sep", $s;', '"$sep"', WRITTEN)
r('expression-pattern', "perl takes the concatenation's value for a pattern, and splits $s on a comma.", S + 'for ("q,r") {\n    my @f = split "," . "", $s;\n}', '. ""', "'.' after split's pattern: perl takes the pattern and what follows it for one expression, a pattern made as the program runs (D229, D356); a comma, then the string")
r('topic-one-argument-outside', 'perl splits $_, which is undef there, with a warning.', 'my @w = split /,/;', 'split', "split with no string, which reads $_, outside the block of a for, a map or a grep: $_ is the value they give their block, and is seen there alone (D17)")
# ---- the arguments
r('four-arguments', 'perl does not compile it: Too many arguments for split.', S + 'my @f = split /,/, $s, 2, 3;', ', 3', 'a fourth argument of split: perl does not compile it, "Too many arguments for split"')
r('statement', 'perl warns: Useless use of split in void context (T921).', S + 'split /,/, $s;', 'split', 'this statement only has a value, and nothing is done with it: perl warns that it is useless')
r('topic-outside', 'perl splits $_, which is undef there, with a warning.', 'my @w = split;', 'split', "split with no argument, which reads $_, outside the block of a for, a map or a grep: $_ is the value they give their block, and is seen there alone (D17)")
# ---- the limit (D357)
r('limit-folded-zero', "perl folds 1 - 1 to 0, and gives the split assigned to two scalars a limit of 3 (T916).", S + 'my ($x, $y) = split /,/, $s, 1 - 1;', '- 1', FOLDED)
r('limit-minus-zero', "perl folds -0 to 0 (T916).", S + 'my ($x, $y) = split /,/, $s, -0;', '-0', FOLDED)
r('limit-length', "perl folds length(\"\") to 0 (T916).", S + 'my @f = split /,/, $s, length("");', 'length', FOLDED)
r('limit-string', 'perl takes "2" for the number 2.', S + 'my @f = split /,/, $s, "2";', '"2"', FOLDED)
r('limit-num', 'perl takes 2.5 for 2, in silence (T908).', S + 'my @f = split /,/, $s, 2.5;', '2.5', FOLDED)
r('limit-sum', 'perl folds 1 + 1 to 2.', S + 'my @f = split /,/, $s, 1 + 1;', '+ 1', FOLDED)
# ---- where one value is wanted (D359)
r('count-captures', "perl's count takes a group a quantifier gave back for one that holds something: 2 for a list of 1 (T912).", 'my $n = split /(\\d)?\\d/, "x1";', 'split', COUNT)
r('test-captures', "perl says true of a split whose list is empty (T912).", 'say "true" if split /(a)?./, "a";', 'split', COUNT)
r('count-captures-plain', "perl gives 3 here, rightly; refused with the rest.", 'my $n = split /(,)/, "a,b";', 'split', COUNT)


def write(first, table=None):
    n = first
    for name, why, body, at, message, nth in (T if table is None else table):
        program = f'# kind: refused\n# {why}\nuse v5.42;\n{body}\n'
        path = f't/{n}-split-ref-{name}'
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
