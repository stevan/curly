use v5.42;
sub f($quiet, Maybe[Int] $m) { if (!defined $m) { if ($quiet) { return "left"; } } say defined($m) ? "still" : "gone"; return "end"; } say f(0, undef);
