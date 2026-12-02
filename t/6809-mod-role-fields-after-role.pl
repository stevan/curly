# kind: refused
# inc: t/6809-mod-role-fields-after-role.lib
# the roles perl warns: Variable "$count" is not available (T880).
use v5.42;
use experimental 'class';
use R;
role Q {
    field $q = 1;
}
class Thing :does(Q, R) { }
say Thing->new->m(1);
