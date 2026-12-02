# kind: refused
# perl calls the method on the string.
use v5.42;
use experimental 'class';
class A {
    sub make($c) {
        return __PACKAGE__->new;
    }
}
