use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { my @r = map { $_ = undef; 1 } $m; say defined($m) ? "still" : "gone"; }
