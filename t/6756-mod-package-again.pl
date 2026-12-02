# kind: refused
# perl joins the two.
use v5.42;
package A {
    sub f() {
        return 1;
    }
}
package A {
    sub g() {
        return 2;
    }
}
