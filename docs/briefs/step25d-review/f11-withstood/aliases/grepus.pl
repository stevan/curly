use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { my @r = grep { undef $_; 1 } $m; say defined($m) ? "still" : "gone"; }
