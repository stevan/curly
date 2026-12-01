# kind: refused
# the roles perl does not compile it (17b-field-private): Global symbol "$x" requires explicit package name.
use v5.42;
use experimental 'class';
role R { field $x = 5; }
class C :does(R) { method m { $x } }
