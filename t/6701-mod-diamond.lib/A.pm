use v5.42;
package A;
use B;
use C;
say "A";
sub names() {
    return B::name() . C::name();
}
