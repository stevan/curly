# kind: fault
# A store through an undef variable makes a container in it, which a Maybe[Int] does not hold (T956).
use v5.42;
my Maybe[Int] $m;
say "before";
$m->[0] = 1;
say "after";
