use v5.42;
use experimental 'class';

# `__CLASS__` in a signature's default: perl's class and 17a take it.
class A :repr(ARRAY) { method m ($x = __CLASS__) { return $x } }
class B :isa(A) { }
say B->new->m;
