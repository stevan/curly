# kind: refused
# the referee refuses it: :repr twice.
use v5.42;
use experimental 'class';
class Box :repr(SCALAR) :repr(ARRAY) { }
