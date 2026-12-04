# kind: refused
# A test with a write of the variable says nothing of it, defined of the assignment itself apart (D393).
use v5.42;
sub take(Int $x) { return 1; }
sub pair($p, $q) { return 1; }
sub pick() { return 3; }
my Maybe[Int] $m = 3;
my $z;
if (($m = pick()) && defined $m) { take($m); }
