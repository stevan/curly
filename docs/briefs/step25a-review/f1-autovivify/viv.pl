# HOLE: a store through a typed Maybe that is undef makes the container in
# the variable (rt_vivify), and no test follows: an Int holds an ArrayRef.
use v5.42;
my Maybe[Int] $m;
$m->[0] = 1;
my Int $n = $m // 0;
say ref($n);
