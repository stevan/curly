use v5.42;
my Maybe[Int] $m = 3; my $i = 0; while (defined($m) && !defined($m = undef) && $i++ < 1) { say defined($m) ? "still" : "gone"; }
