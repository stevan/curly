# kind: refused
# A statement with a write of the variable is not narrowed, but the right side of $v = E (T972).
use v5.42;
sub take(Int $x) { return 1; }
sub pair($p, $q) { return 1; }
sub pick() { return 3; }
my Maybe[Int] $m = 3;
my $z;
if (defined $m) { $z = pair($m = undef, take($m)); }
