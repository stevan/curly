use v5.42;
use experimental 'class';
use Test qw(ok);
class C {
    method ok { "method ok" }
    method m { ok(1, "from m") }
}
my $c = C->new;
$c->m;
say $c->ok;
