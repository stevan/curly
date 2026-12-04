use v5.42;
my Maybe[Int] $m = 3; say defined($m) ? "still" : "gone" if defined($m) && !defined($m = undef);
