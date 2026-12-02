# kind: refused
# inc: t/6955-mod-import-missing-module.lib
# perl dies (T847): Can't locate Nope.pm in @INC; the module that is not there is what is refused, whatever its list.
use v5.42;
use Test;
use Nope qw(:all);
