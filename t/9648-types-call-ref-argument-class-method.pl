# kind: refused
# A class method's parameters come after the class (D386).
use v5.42;
use experimental "class";
class C { sub make($class, Int $n) { return $class->new; } }
C->make("x");
