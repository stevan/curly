use v5.42; use experimental 'class';
role R { field $r = "r"; method get { $r } method set($v) { $r = $v } }
class P { field $p = "p"; method p { $p } }
class C :isa(P) :does(R) { }
class D :does(R) { field $d = "d"; method d { $d } }
my $c = C->new; my $o = D->new; $c->set("c"); $o->set("o");
say $c->get, $c->p, $o->get, $o->d;
