use v5.42;
my Maybe[Int] $m; my Maybe[Int] $k = 1; if (defined($m // $k)) { say defined($m) ? "still" : "gone"; }
