use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { my Maybe[Int] $m = $m; $m = undef; say defined($m) ? "still" : "gone"; }
