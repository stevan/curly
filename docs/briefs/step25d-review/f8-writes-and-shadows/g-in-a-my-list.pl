use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { my ($x, $y) = (1, $m = undef); say defined($m) ? "still" : "gone"; }
