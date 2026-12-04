use v5.42;
use experimental "class";
# What mends it: the field's type. No message says so.
class A { method m() returns Int { return 1 } }
class B :isa(A) { field Int $m :reader = 2; }
my A $o = B->new; my Int $n = $o->m; say $n;
