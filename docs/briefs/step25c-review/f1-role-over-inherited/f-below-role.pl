use v5.42;
use experimental "class";
class A { method m { return 0 } }
role R { method m returns Int { return 1 } }
class B :isa(A) :does(R) { }
class C :isa(B) { method m { return "x" } }
my R $r = C->new;
my Int $n = $r->m;
say "n is $n";
