# kind: refused
# perl reads \. as the dot itself.
use v5.42;
my $s = "a,b";
my @f = split "\\.", $s;
