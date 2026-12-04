use v5.42;
use experimental "class";
class A { method m returns Int { return 1 } }
role R { method m returns Str { return "r" } }
class C :isa(A) :does(R) { method m returns Str { return "c" } }
my A $o = C->new;
my Int $n = $o->m;
say "n is $n";
