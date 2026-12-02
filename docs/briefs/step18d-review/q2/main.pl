use v5.42;
use experimental 'class';
class C { method m { ok(1, "in C") } }
use Test qw(ok);
C->new->m;
