# kind: refused
# inc: t/6808-mod-role-fields-after-parent.lib
# the roles perl warns: Variable "$count" is not available, and the method reads undef (T880).
use v5.42;
use experimental 'class';
use R;
class Impl {
    field $z = 1;
}
class Thing :isa(Impl) :does(R) { }
say Thing->new->m(1);
