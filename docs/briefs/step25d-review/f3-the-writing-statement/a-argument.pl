use v5.42;
sub keep($p, $q) { say defined($q) ? "still" : "gone"; return $q; } my Maybe[Int] $m = 3; if (defined $m) { $m = keep($m = undef, $m); }
