use v5.42;
sub f(Maybe[Int] $m) { my $g = sub { return "left" unless defined $m; 1 }; $g->(); say defined($m) ? "still" : "gone"; return "end"; } say f(undef);
