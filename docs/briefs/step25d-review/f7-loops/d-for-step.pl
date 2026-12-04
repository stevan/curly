use v5.42;
my Maybe[Int] $m = 3; my @seen; for (my $i = 0; defined $m; push @seen, defined($m) ? "still" : "gone") { $m = undef; } say "@seen";
