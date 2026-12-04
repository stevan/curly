# kind: fault
# An instance of a class with a representation has no stamp (D377).
use v5.42;
use experimental "class";
class Stack :repr(ARRAY) { }
sub pass($x) { return $x; }
my ArrayRef $plain = Stack->new;
say "before";
my ArrayRef[Int] $r = pass(Stack->new);
say "after";
