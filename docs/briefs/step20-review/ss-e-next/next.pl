use v5.42;
# 'next' or 'last' in an /e replacement leaves the substitution, and perl
# warns that it does. The language takes '... and next' as an expression
# (a loop's 'COND and next;'), and the rules for /e refuse a match, ';'
# and 'my', not a loop control.
my $s = "x1x";
for my $i (1 .. 2) {
    $s =~ s/x/$i == 1 and next/e;
    say "after $i";
}
say "[$s]";
