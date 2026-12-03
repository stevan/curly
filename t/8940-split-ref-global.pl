# kind: refused
# perl warns: Use of /g modifier is meaningless in split.
use v5.42;
my $s = "a,b";
my @f = split /,/g, $s;
