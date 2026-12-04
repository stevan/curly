use v5.42;
my Maybe[Int] $m; for my $i (1, 2) { my @r = map { next unless defined $m; 1 } (1); say defined($m) ? "still" : "gone"; }
