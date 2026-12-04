use v5.42;
sub f($quiet, Maybe[Int] $m) { if (!defined $m) { say "undef"; return "left" if $quiet; } say defined($m) ? "still" : "gone"; return "end"; } say f(0, undef);
