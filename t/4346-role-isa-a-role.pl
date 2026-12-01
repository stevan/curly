# kind: refused
# the roles perl dies: Class :isa attribute requires a class but "R" is not one.
use v5.42;
use experimental 'class';
role R { }
class C :isa(R) { }
