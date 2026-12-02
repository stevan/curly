# kind: refused
# T888: perl keeps _ in main, and Q::_(2) dies: Undefined subroutine &Q::_ called.
use v5.42;
package Q {
    sub _ ($t) {
        return "Q::_ $t";
    }
}
say Q::_(2);
