use v5.42;
my Maybe[Int] $m; my @e; $m //= 5 for @e; say defined($m) ? "still" : "gone";
