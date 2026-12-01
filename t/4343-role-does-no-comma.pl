# kind: refused
# the roles perl dies (T812-blank): Invalid version format (version required).
use v5.42;
use experimental 'class';
role A { }
role B { }
class C :does(A B) { }
