use v5.42;
use experimental "class"; my Maybe[Int] $m = 3; class K { method clear() { $m = undef; } } my $k = K->new; if (defined $m) { $k->clear; say defined($m) ? "still" : "gone"; }
