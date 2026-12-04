use v5.42;
my Maybe[Int] $m = 3; for my $i (1, 2) { if ($i == 1) { next unless defined $m; } say defined($m) ? "still" : "gone"; $m = undef; }
