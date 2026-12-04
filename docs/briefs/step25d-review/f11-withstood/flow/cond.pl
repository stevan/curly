use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { say "in"; if (!defined($m = undef)) { say defined($m) ? "still" : "gone"; } }
