# kind: refused
# inc: t/6939-mod-import-block-sub-same-name.lib
# T881: perl warns "Subroutine ok redefined", and Q::ok(...) dies: Undefined subroutine &Q::ok called.
use v5.42;
use Test qw(ok);
package Q {
    sub ok ($a, $b) {
        return 1;
    }
}
