# kind: refused
# perl calls it with "Q" first (T854): Too many arguments.
use v5.42;
package Q {
    sub f() {
        return 1;
    }
}
say Q->f;
