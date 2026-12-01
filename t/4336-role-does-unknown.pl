# kind: refused
# the roles perl dies: Can't locate Nope.pm in @INC.
use v5.42;
use experimental 'class';
class C :does(Nope) { }
