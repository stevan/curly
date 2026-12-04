use v5.42;
my Maybe[Int] $m; my %h; $m //= $h{x}; say defined($m) ? "still" : "gone";
