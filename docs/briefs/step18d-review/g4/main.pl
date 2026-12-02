use v5.42;
use experimental 'class';
class C { field $v = 3; method m { $v } }
use Test qw(ok);
class D { method ok { "D ok" } }
ok(C->new->m);
