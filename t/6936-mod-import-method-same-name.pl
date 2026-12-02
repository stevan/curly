# kind: refused
# inc: t/6936-mod-import-method-same-name.lib
# T881: perl warns "Subroutine ok redefined", and a bare ok(...) in the file is then the method: Cannot invoke method "ok" on a non-instance.
use v5.42;
use experimental 'class';
use Test qw(ok);
class K {
    method ok ($x) {
        return $x;
    }
}
