# kind: refused
# A && B false says nothing of either (D393).
use v5.42;
my Maybe[Int] $m = 1;
my $c = 1;
if (!(defined $m && $c)) { say "no"; }
unless (defined $m && $c) { my Int $n = $m; }
