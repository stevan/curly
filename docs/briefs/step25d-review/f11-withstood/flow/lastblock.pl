use v5.42;
my Maybe[Int] $m; { last unless defined $m; say "in"; } say defined($m) ? "still" : "gone";
