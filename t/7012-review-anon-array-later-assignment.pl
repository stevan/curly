# kind: refused
# perl prints y (T733).
use v5.42;
my $x = 'x';
my $r = [$x, ($x = 'y')];
say $r->[0];
