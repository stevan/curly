# kind: fault
# perl prints 1: a my method too (T731).
use v5.42;
use experimental 'class';
class A {
    my method hook { }
    method count { my @l = $self->&hook; return scalar(@l) }
}
say A->new->count;
