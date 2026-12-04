use v5.42;
my Maybe[Int] $m; my $i = 0; until (defined $m) { say defined($m) ? "still" : "gone"; $m = 1; }
