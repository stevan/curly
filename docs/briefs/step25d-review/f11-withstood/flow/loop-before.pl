use v5.42;
sub f(Maybe[Int] $m) { return "left" unless defined $m; for my $i (1, 2) { say defined($m) ? "still" : "gone"; $m = undef; } return "end"; } say f(3);
