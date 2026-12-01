# kind: refused
# the roles perl dies at construction (T801): Required parameter 'x' is missing for "C" constructor.
use v5.42;
use experimental 'class';
role R { field $x :param; }
class C :does(R) { field $y :param(x); }
