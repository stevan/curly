use v5.42;
use experimental "class";
# $self in a role's closure, the class and a class below each saying a method again.
role R { method m() returns Int { return 1 } method go() { my $f = sub { my Int $k = $self->m; return $k + $self->extra }; return $f->() } }
class C :does(R) { method m() returns Int { return 7 } method extra() returns Str { return "1" } }
class D :isa(C) { method extra() returns Str { return "2" } }
say C->new->go; say D->new->go;
