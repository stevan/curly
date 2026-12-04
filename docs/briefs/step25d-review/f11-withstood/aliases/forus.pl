use v5.42;
my Maybe[Int] $m = 3; if (defined $m) { for ($m) { $_ = undef; } say defined($m) ? "still" : "gone"; }
