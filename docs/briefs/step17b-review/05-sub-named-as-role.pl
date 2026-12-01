use v5.42; use experimental 'class';
role R { }
class C :does(R) { }
sub R { "Q" }
say((C->new does R) ? 1 : 0);
