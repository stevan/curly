use v5.42;
package A;
use B;
sub f :export ($x) {
    return "A::f " . B::g($x);
}
1;
