use v5.42;
my Maybe[Int] $m = 3; my Maybe[Int] $k; say defined($m) ? defined($k) ? "both" : "m only" : "none";
