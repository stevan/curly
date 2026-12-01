# kind: refused
# the roles perl takes the role's method in silence; C->mm dies.
use v5.42;
use experimental 'class';
role R { method mm { "role" } }
class C :does(R) { sub mm($class) { "class" } }
