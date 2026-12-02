# kind: refused
# perl warns: Subroutine f redefined (T852).
use v5.42;
package A {
    sub f() {
        return 1;
    }
    sub f() {
        return 2;
    }
}
