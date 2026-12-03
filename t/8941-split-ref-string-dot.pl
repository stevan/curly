# kind: refused
# perl takes . for any character, and gives no fields at all (E24-split-dot).
use v5.42;
my $s = "a,b";
my @f = split ".", $s;
