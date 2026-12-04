use v5.42;
use experimental "class"; my Maybe[Int] $m = 3; class K { method DESTROY { $m = undef; } } if (defined $m) { { my $k = K->new; } say defined($m) ? "still" : "gone"; }
