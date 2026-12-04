use v5.42;
sub f(Maybe[Int] $m) { return "left" unless defined($m) && !defined($m = undef); say defined($m) ? "still" : "gone"; return "end"; } say f(3);
