# kind: refused
# the roles perl dies (T804-resolve): Method 'v' conflicts between "A" and "B".
use v5.42;
use experimental 'class';
role A { method v { 1 } }
role B { method v { 2 } }
class C :does(A, B) { field $v :reader = 3; }
