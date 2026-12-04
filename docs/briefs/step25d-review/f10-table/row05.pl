use v5.42;
my Maybe[Int] $m = 3; my $clear = sub { $m = undef; }; if (defined $m) { $clear->(); say defined($m) ? "still" : "gone"; }
