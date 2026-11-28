# kind: refused
# perl prints x!: a field before a method that changes it (T733, D172).
use v5.42;
use experimental 'class';
class A {
    field $x = 'x';
    method bump { $x .= '!'; return 'b' }
    method run { return [$x, $self->bump]->[0] }
}
say A->new->run;
