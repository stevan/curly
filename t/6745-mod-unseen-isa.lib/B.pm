use v5.42;
use experimental 'class';
package B;
sub g() {
    return 1;
}
class Base {
    method hi {
        return "hi";
    }
}
role Rr {
    method r {
        return "r";
    }
}
