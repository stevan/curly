use v5.42; use experimental 'class';
role R { }
class C :does(R) { }
class Q { sub R($c) { "Q" } method t($o) { ($o does R) ? 1 : 0 } }
say Q->new->t(C->new);
