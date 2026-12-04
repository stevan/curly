use v5.42;
my Maybe[Int] $m = 3; sub f($p) { $p = undef; } if (defined $m) { f($m); say defined($m) ? "still" : "gone"; }
