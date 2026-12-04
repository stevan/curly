# Held to a method two classes up, and the class's own over it: it keeps to the declaration (D385).
use v5.42;
use experimental "class";
class A { method m() returns Int { return 1; } }
class B :isa(A) { }
class C :isa(B) { method m() returns Int { return 7; } }
my A $o = C->new;
my Int $n = $o->m;
say $n + 1;
