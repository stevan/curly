# kind: refused
# A && B false says nothing, of what A says when false neither (D393).
use v5.42;
my Maybe[Int] $m = 3;
my $c = 0;
if (!(!defined($m) && $c)) { my Int $n = $m; }
