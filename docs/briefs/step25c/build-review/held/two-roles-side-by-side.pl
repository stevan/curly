use v5.42;
use experimental "class";
# Two roles require one name, Int and Str: Int is under Str (D366), so one method keeps both.
role R { method m returns Int; }
role S { method m returns Str; }
class C :does(R, S) { method m() returns Int { return 1 } }
my S $s = C->new; my Str $x = $s->m; say "x is $x";
my R $r = C->new; my Int $y = $r->m; say "y is $y";
