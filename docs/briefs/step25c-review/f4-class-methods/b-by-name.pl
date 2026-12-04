use v5.42;
use experimental "class";
class A { sub kind($class) returns Int { return 1 } }
class B :isa(A) { sub kind($class) returns Str { return "b" } }
class C :isa(B) { }
my Int $k = A->kind;
my Str $s = C->kind;
say "$k $s";
