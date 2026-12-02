# kind: refused
# inc: t/6747-mod-module-bare-main.lib
# perl dies when it is called: Undefined subroutine &main::helper, the module having no package.
use v5.42;
use M;
sub helper() {
    return "h";
}
