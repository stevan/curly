use v5.42;
use experimental "class"; my Maybe[Int] $m = 3; class K { field $x = ($m = undef); } if (defined $m) { K->new; say defined($m) ? "still" : "gone"; }
