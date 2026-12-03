# kind: refused
# substr of four arguments leaves a string (T949).
use v5.42;
my Int $n = 512;
substr($n, 0, 1, "x");
