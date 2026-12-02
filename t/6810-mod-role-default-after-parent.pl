# kind: refused
# inc: t/6810-mod-role-default-after-parent.lib
# the roles perl warns: Variable "$count" is not available, and the default is undef (T880).
use v5.42;
use experimental 'class';
use D;
class Impl {
    field $z = 1;
}
class Thing :isa(Impl) :does(D) { }
say Thing->new->m;
