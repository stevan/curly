# kind: refused
# perl reads a* as a pattern, and splits between characters where there is no a.
use v5.42;
my $s = "a,b";
my @f = split "a*", $s;
