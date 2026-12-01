# kind: refused
# the roles perl reaches the class's class method: 3 30 D.
use v5.42;
use experimental 'class';
role R { method make { __CLASS__->build(3) } }
class C :does(R) { field $n :param; sub build($class, $n) { $class->new(n => $n) } }
