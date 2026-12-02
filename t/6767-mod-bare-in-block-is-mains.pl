# kind: refused
# perl dies at the call (T854): Undefined subroutine &Q::helper.
use v5.42;
sub helper() {
    return 1;
}
package Q {
    sub g() {
        return helper();
    }
}
