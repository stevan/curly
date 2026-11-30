# kind: refused
# A name is a method or a class method in the whole program (D323).
use v5.42;
use experimental 'class';
class P { sub size ($class) { return 0 } }
class Q { method size { return 1 } }
