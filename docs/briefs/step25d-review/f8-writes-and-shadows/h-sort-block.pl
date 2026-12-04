use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { my @s = sort { $m = undef; $a <=> $b } (2, 1); say defined($m) ? "still" : "gone"; }
