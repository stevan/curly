# kind: refused
# the roles perl dies (T804): Method 'x' conflicts between "R".
use v5.42;
use experimental 'class';
role R { method x { "role" } }
class C :does(R) { field $x :reader = 1; }
