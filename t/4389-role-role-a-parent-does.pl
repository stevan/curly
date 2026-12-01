# kind: refused
# the roles perl composes it again (T802): its fields twice, its defaults and ADJUSTs run twice.
use v5.42;
use experimental 'class';
role R { field $n = 0; }
class P :does(R) { }
class C :isa(P) :does(R) { }
