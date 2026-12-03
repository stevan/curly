# kind: refused
# chop leaves a string (T949).
use v5.42;
my Num $x = 0.05;
chop($x);
