# kind: refused
# the roles perl runs it (T806): 1.
use v5.42;
use experimental 'class';
role R { }
class C :does(R) { }
my $n = "R";
say((C->new does $n) ? 1 : 0);
