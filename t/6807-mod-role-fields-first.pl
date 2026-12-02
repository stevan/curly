# inc: t/6807-mod-role-fields-first.lib
# T880: a role of another file whose fields stand first in the class reads its file's variable; the class's own fields come after, and so does a second role's.
use v5.42;
use experimental 'class';
use R;
role Q {
    field $q = 1;
    method q {
        return $q;
    }
}
class Thing :does(R, Q) {
    field $own = 5;
    method own {
        return $own;
    }
}
my $t = Thing->new;
say $t->m(1);
say $t->m(1);
say $t->through(2);
say $t->q + $t->own;
