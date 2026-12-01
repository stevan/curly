# kind: refused
# the roles perl dies (T811-two-roles): Field '$x' conflicts.
use v5.42;
use experimental 'class';
role A { field $x :param; }
role B { field $x :param; }
class C :does(A, B) { }
