# kind: refused
# the roles perl dies (T818): Method 'set_x' conflicts between "R".
use v5.42;
use experimental 'class';
role R { method set_x($v) { "role" } }
class C :does(R) { field $x :writer = 1; }
