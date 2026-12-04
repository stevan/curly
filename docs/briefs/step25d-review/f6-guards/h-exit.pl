use v5.42;
my Maybe[Int] $m = 3; exit(3) unless defined $m; say defined($m) ? "still" : "gone";
