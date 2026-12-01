# kind: refused
# perl dies, Unrecognized class attribute repr (T832).
use v5.42;
use experimental 'class';
class Box :repr { }
