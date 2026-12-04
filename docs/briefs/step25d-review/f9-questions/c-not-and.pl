use v5.42;
my Maybe[Int] $m; my $c = 0; if (not defined $m && $c) { say defined($m) ? "still" : "gone"; } else { say "else"; }
