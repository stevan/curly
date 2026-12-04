# kind: refused
# An arm with a write of the variable anywhere in it is not narrowed (T971).
use v5.42;
sub take(Int $x) { return 1; }
sub pair($p, $q) { return 1; }
sub pick() { return 3; }
my Maybe[Int] $m = 3;
my $z;
my $r = defined($m) ? pair($m = undef, take($m)) : 0;
