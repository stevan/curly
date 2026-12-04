use v5.42;
my Maybe[Int] $m; do { say defined($m) ? "still" : "gone"; } until (defined $m) || 1;
