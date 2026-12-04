use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { { my Maybe[Int] $m = undef; say defined($m) ? "inner still" : "inner gone"; } say defined($m) ? "still" : "gone"; }
