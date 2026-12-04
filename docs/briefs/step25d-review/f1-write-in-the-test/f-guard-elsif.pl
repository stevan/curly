use v5.42;
sub f(Maybe[Int] $m) { if (!defined $m) { return "left"; } elsif (!defined($m = undef)) { say "elsif"; } say defined($m) ? "still" : "gone"; return "end"; } say f(3);
