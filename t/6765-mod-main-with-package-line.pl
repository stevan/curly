# kind: refused
# perl dies (T865): Undefined subroutine &main::f.
use v5.42;
package App;
sub f() {
    return 1;
}
say main::f();
