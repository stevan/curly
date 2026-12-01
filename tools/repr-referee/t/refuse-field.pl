use v5.42;
use experimental "class";
# refuse: `field` in a class with a representation
class A :repr(ARRAY) { field $x; }
