use v5.42;
my Maybe[Int] $m = 3; my $i = 0; until (!defined($m) && $i++ > 0) { say defined($m) ? "still" : "gone"; $m = undef; }
