use v5.42; use experimental 'class';
role R { method R { "m" } method t { ($self does R) ? 1 : 0 } }
class C :does(R) { }
say C->new->t;
