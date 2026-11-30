# kind: refused
# perl compiles it and dies when the call is made: Can't locate object method "_" via package "A" (T732).
use v5.42;
use experimental 'class';
class A {
    field $x :writer(_) = 1;
    method x { return $x }
}
say A->new->_(4)->x;
