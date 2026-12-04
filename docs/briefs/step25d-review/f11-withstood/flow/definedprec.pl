use v5.42;
my Maybe[Int] $m; my $c = 1; if (defined $m // $c) { say defined($m) ? "still" : "gone"; }
