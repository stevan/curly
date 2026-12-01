# kind: refused
# the referee refuses it: no representation STR; perl cannot tell a string's scalar from a number's (D339).
use v5.42;
use experimental 'class';
class Box :repr(STR) { }
