use v5.42;
my Maybe[Int] $m; if (not defined $m and 1) { say "A"; } else { say defined($m) ? "still" : "gone"; }
