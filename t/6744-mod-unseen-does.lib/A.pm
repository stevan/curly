use v5.42;
package A;
use B;
sub f() {
    return B::g();
}
