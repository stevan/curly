use v5.42; use experimental 'class';
role R { }
class C :does(R) { method R { "x" } method t { ($self does R) ? 1 : 0 } }
say C->new->t;
