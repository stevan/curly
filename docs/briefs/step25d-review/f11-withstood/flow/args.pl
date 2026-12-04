use v5.42;
my Maybe[Int] $m = 3; sub f($p, $q) { return defined($p) ? "still" : "gone" } if (defined $m) { say f($m, $m = undef); }
