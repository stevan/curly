# kind: refused
# A class method called on a class's name names one sub (D383).
use v5.42;
use experimental "class";
class A { sub kind($class) returns Str { return "a"; } }
my Int $k = A->kind;
