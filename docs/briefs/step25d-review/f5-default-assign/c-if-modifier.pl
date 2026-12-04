use v5.42;
my Maybe[Int] $m; my $c = 0; $m //= 5 if $c; say defined($m) ? "still" : "gone";
