use v5.42;
my Maybe[Int] $m = 1; my Maybe[Int] $k; unless (defined($m) && defined($k)) { say defined($m) ? "still" : "gone"; }
