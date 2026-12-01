# kind: refused
# the roles perl dies at construction (T801-roles): Required parameter 'x' is missing for "S" constructor.
use v5.42;
use experimental 'class';
role R { field $x :param; }
role S { field $y :param(x); }
class C :does(R, S) { }
