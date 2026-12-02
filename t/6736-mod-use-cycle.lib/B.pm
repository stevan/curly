use v5.42;
package B;
use A;
sub g() {
    return A::f();
}
