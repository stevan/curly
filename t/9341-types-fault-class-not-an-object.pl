# kind: fault
# What is no object is of no class (T945).
use v5.42;
use experimental "class";
class Point { }
sub make() { return 7; }
say "before";
my Point $p = make();
say "carried on: $p";
