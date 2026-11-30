# kind: refused
# perl compiles it and dies when the call is made: Undefined subroutine &D::down called (T730).
use v5.42;
use experimental 'class';
class D {
    my method down($n) { return $n == 0 ? 0 : 1 + $self->&down($n - 1) }
    method go($n) { return $self->&down($n) }
}
say D->new->go(2);
