use v5.42;
sub show($p, $q) { return defined($q) ? "still" : "gone" } my Maybe[Int] $m = 3; say defined($m) ? show($m = undef, $m) : "undef";
