use v5.42;
sub g() { return undef } my Maybe[Int] $m = 1; my Maybe[Int] $k = 1; if (defined($k = $m = g() // undef)) { say "d"; } else { say defined($m) ? "still" : "gone"; }
