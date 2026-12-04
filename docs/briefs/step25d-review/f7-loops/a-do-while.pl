use v5.42;
my Maybe[Int] $m; do { say defined($m) ? "still" : "gone"; $m = undef; } while (defined $m);
