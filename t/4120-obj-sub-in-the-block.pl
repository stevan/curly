# A sub in a class's block is a class method (D323; it was refused, D171,
# until then): perl calls it with the class's name first (T411-sub).
use v5.42;
use experimental 'class';
class P { sub make ($class) { return "made by $class" } }
say P->make;
