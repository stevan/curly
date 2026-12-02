# kind: refused
# inc: t/6757-mod-package-again-across.lib
# perl joins the two.
use v5.42;
use A;
package A {
    sub g() {
        return 2;
    }
}
