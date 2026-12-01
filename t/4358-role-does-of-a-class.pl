# kind: refused
# the roles perl runs it (T807): false whatever the object.
use v5.42;
use experimental 'class';
class P { }
my $o = P->new;
say(($o does P) ? 1 : 0);
