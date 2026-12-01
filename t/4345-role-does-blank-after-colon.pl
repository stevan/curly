# kind: refused
# the roles perl runs it.
use v5.42;
use experimental 'class';
role A { }
class C : does(A) { }
