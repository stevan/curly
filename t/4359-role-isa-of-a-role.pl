# kind: refused
# the roles perl runs it (T807): false whatever the object.
use v5.42;
use experimental 'class';
role R { }
class C :does(R) { }
my $o = C->new;
say(($o isa R) ? 1 : 0);
