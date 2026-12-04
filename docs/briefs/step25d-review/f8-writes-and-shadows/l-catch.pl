use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { try { die "x\n" } catch ($m) { say "c $m" } say defined($m) ? "still" : "gone"; }
