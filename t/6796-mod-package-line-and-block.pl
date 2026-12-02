# A package line and a block of another package: after the block, a sub and a bare call are the file's package's again.
use v5.42;
package App;
sub name() {
    return "App";
}
package Q {
    sub name() {
        return "Q";
    }
}
sub after() {
    return name() . " " . __PACKAGE__;
}
say after();
say App::after();
say name(), " ", Q::name();
