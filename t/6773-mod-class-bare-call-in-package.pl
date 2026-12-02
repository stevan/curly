# kind: refused
# perl looks it up in the class's package (T422, T854): Undefined subroutine &Kk::helper.
use v5.42;
use experimental 'class';
package Qq;
sub helper() {
    return 1;
}
class Kk {
    method m {
        return helper();
    }
}
