use v5.42;
use experimental "class";
role R { method m returns Int; }
role S { method m returns Str; }
class C :does(S, R) { method m() returns Str { return "s" } }
my R $s = C->new; my Int $x = $s->m; say "x is $x";
