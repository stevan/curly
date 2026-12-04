use v5.42;
use experimental "class";
class A { method m returns Int { return 1 } }
role R { method m returns Str { return "x" } }
class B :isa(A) :does(R) { }
my A $o = B->new;
my Int $n = $o->m;
say "n is $n";
