# kind: refused
# the roles perl does not compile it (T816): Global symbol "$late" requires explicit package name.
use v5.42;
use experimental 'class';
role R { method m { $late } }
my $late = 5;
class C :does(R) { }
