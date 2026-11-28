# kind: refused
# perl does not compile it: Can't use global &_ in "my" (T732).
use v5.42;
use experimental 'class';
class A {
    my method _ { return 2 }
    method m { return $self->&_ }
}
say A->new->m;
