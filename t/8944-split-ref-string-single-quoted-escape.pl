# kind: refused
# perl reads the single-quoted \t as a tab, in the pattern.
use v5.42;
my $s = "a,b";
my @f = split '\t', $s;
