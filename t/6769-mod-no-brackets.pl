# kind: refused
# perl calls it (T854).
use v5.42;
package Q {
    sub f() {
        return 1;
    }
}
say Q::f;
