# kind: refused
# perl prints x!: a field before a new whose ADJUST changes it (T733, D178).
use v5.42;
use experimental 'class';
class A {
    field $x :reader = 'x';
    field $o :param = undef;
    ADJUST { $o->bump if defined $o }
    method bump { $x .= '!'; return 'b' }
    method run { return { p => $x, q => A->new(o => $self) }->{p} }
}
say A->new->run;
