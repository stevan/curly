# kind: refused
# the roles perl dies: Class attribute does requires a value.
use v5.42;
use experimental 'class';
class C :does() { }
