use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { undef($m); say defined($m) ? "still" : "gone"; }
