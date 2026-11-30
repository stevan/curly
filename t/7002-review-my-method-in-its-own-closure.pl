# kind: refused
# perl runs it while the closure is not called, and dies when it is: Undefined subroutine &D::down called (T730).
use v5.42;
use experimental 'class';
class D {
    my method down($n) {
        my $f = sub { return $self->&down(0) };
        return $n == 0 ? 0 : $f->();
    }
    method go($n) { return $self->&down($n) }
}
say D->new->go(0);
