# kind: refused
# inc: t/6746-mod-module-names-main.lib
# perl dies as M loads (T850): Undefined subroutine &main::helper.
use v5.42;
use M;
sub helper() {
    return "h";
}
