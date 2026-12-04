use v5.42;
sub f(Maybe[Int] $m) { try { return "left" unless defined $m; } catch ($e) { } say defined($m) ? "still" : "gone"; return "end"; } say f(undef);
