# kind: refused
# perl takes the string's value for a pattern.
use v5.42;
my $s = "a,b";
my $sep = ",";
my @f = split "$sep", $s;
