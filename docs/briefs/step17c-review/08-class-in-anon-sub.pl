use v5.42;
use experimental 'class';

# `__CLASS__` in a sub inside a method: perl's class does not compile it,
# and neither does 17a; the referee makes it `(ref $self)` and runs.
class A :repr(ARRAY) {
    method m () {
        my $f = sub () { return __CLASS__ };
        return $f->();
    }
}
say A->new->m;
