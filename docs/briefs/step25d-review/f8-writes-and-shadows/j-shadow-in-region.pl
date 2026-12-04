use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { my Maybe[Int] $m; say defined($m) ? "still" : "gone"; }
