use v5.42; use experimental 'class';
role R { method v; } class P { method v { 1 } }
class C :does(R) :isa(P) { }
say C->new->v;
