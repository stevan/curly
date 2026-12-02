use v5.42;
package C;
use D;
say "C";
sub name() {
    return "c" . D::step();
}
