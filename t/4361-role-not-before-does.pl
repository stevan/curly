# kind: refused
# the roles perl warns (T810): Possible precedence problem between ! and role composition test.
use v5.42;
use experimental 'class';
role R { }
class C :does(R) { }
my $o = C->new;
say((!$o does R) ? 1 : 0);
