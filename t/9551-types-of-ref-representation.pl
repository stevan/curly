# kind: refused
# An instance of a class with a representation has no stamp (D377).
use v5.42;
use experimental "class";
class Stack :repr(ARRAY) { }
my ArrayRef[Int] $r = Stack->new;
