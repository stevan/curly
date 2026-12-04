use v5.42;
use experimental "class";
# A parent's reader meeting the requirement: the class has an empty block,
# and "write returns Int" is of a field in another class.
role R0 { method m returns Int; }
class P { field $m :reader = 3; }
class C :isa(P) :does(R0) { }
say C->new->m;
