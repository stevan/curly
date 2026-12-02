use v5.42;
package B;
use D;
say "B";
sub name() {
    return "b" . D::step();
}
