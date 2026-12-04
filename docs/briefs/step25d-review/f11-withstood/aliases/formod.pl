use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { $_ = undef for $m; say defined($m) ? "still" : "gone"; }
