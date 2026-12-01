# kind: refused
# the roles perl runs it (T807): false.
use v5.42;
use experimental 'class';
class C { }
say((C->new does Nope) ? 1 : 0);
