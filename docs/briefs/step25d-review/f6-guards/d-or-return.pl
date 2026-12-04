use v5.42;
sub f(Maybe[Int] $m) { defined($m) or return "left"; say defined($m) ? "still" : "gone"; return "end"; } say f(undef);
