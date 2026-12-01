# kind: refused
# the roles perl runs it, and does not compose the sub (T421): a call of it on a class dies.
use v5.42;
use experimental 'class';
role R { sub make($c) { 1 } }
