# kind: refused
# perl compiles it and dies when the call is made: Can't locate object method "SIG" via package "A" (T732).
use v5.42;
use experimental 'class';
class A {
    method SIG { return 1 }
}
say A->new->SIG;
