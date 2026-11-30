# kind: refused
# A class named by what another value holds stays out (D173, D323).
use v5.42;
use experimental 'class';
class P { sub of ($class) { my $c = $class; return $c->new } }
