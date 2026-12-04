use v5.42;
sub f() { return undef; } my Maybe[Int] $m; $m //= f(); say defined($m) ? "still" : "gone";
