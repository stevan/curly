# kind: refused
# perl runs my CLASS $x; with no value, and here a class's name does not hold undef (T945).
use v5.42;
use experimental "class";
class Point { }
my Point $p;
