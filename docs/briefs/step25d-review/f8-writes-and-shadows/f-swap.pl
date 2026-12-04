use v5.42;
my Maybe[Int] $m = 3; my Maybe[Int] $u; if (defined $m) { ($m, $u) = ($u, $m); say defined($m) ? "still" : "gone"; }
