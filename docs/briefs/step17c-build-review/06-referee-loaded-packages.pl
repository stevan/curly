use v5.42;
use experimental 'class';
class Sub::Util :repr(HASH) {
    method set_subname () { return "mine" }
}
class List::Util :repr(ARRAY) { method sum () { my $t = 0; $t += $_ for @$self; $t } }
my $u = Sub::Util->new;
say $u->set_subname;
say List::Util->new(1, 2, 3)->sum;
