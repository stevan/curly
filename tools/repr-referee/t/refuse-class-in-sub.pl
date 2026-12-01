use v5.42;
use experimental "class";
# refuse: `__CLASS__` in a sub within a method
class A :repr(ARRAY) {
    method m () {
        my $f = sub () { return __CLASS__ };
        return $f->();
    }
}
say A->new->m;
