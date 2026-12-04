use v5.42;
sub f($c, Maybe[Int] $m) { if ($c) { say "c"; } elsif (!defined $m) { return "left"; } say defined($m) ? "still" : "gone"; return "end"; } say f(1, undef);
