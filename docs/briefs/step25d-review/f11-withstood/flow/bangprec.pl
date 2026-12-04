use v5.42;
my Maybe[Int] $m; my $c = 0; if (!defined $m && $c) { say "then"; } else { say defined($m) ? "still" : "gone"; }
