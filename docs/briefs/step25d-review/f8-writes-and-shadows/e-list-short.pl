use v5.42;
my Maybe[Int] $m = 3; my $x; if (defined $m) { ($x, $m) = (1); say defined($m) ? "still" : "gone"; }
