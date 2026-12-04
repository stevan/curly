use v5.42;
sub f(Maybe[Int] $m) { for my $i (1) { return "left" unless defined $m; } say defined($m) ? "still" : "gone"; return "end"; } say f(undef);
