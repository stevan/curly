# kind: refused
# perl compiles it and dies when the call is made: Can't locate object method "_" via package "A" (T732).
use v5.42;
use experimental 'class';
class A {
    field $x :reader(_) = 1;
}
say A->new->_;
