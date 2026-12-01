# kind: refused
# the referee refuses it: the roles perl composes into its own class alone.
use v5.42;
use experimental 'class';
role R { }
class A :repr(CODE) :does(R) { }
