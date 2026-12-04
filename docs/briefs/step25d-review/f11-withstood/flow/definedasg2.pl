use v5.42;
my Maybe[Int] $m; if (!defined($m = 5)) { say "no"; } else { say defined($m) ? "still" : "gone"; }
