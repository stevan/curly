use v5.42;
my Maybe[Int] $m = 3; sub clear() { $m = undef; } if (defined $m) { clear(); say defined($m) ? "still" : "gone"; }
