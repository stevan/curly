# Held to a parent's reader, and the reader of the class's own field of the name: it keeps to the declaration (D385).
use v5.42;
use experimental "class";
class A { field Int $m :reader = 1; }
class C :isa(A) { field Int $m :reader = 7; }
my A $o = C->new;
my Int $n = $o->m;
say $n + 1;
