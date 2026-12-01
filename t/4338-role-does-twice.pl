# kind: refused
# the roles perl runs it (T812): :does(A) :does(B) is both.
use v5.42;
use experimental 'class';
role A { }
role B { }
class C :does(A) :does(B) { }
