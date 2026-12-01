# kind: refused
# the referee refuses it: no place for a field in a blessed hash.
use v5.42;
use experimental 'class';
class A :repr(HASH) { field $x; }
