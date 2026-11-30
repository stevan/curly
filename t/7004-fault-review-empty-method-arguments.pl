# kind: fault
# perl prints 3: the object and both arguments (T731).
use v5.42;
use experimental 'class';
class A {
    method hook { }
    method all { return $self->hook(1, 2) }
}
my $o = A->new;
my $s = $o->hook(1, 2);
say defined($s) ? 'defined' : 'undef';
my @l = $o->all;
say scalar(@l);
