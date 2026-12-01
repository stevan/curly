# kind: refused
# the roles perl dies at `$self does R` (T817): Cannot invoke method "R" on a non-instance.
use v5.42;
use experimental 'class';
role R { }
class C :does(R) { method R { "x" } }
