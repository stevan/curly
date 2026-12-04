# kind: fault
# A //= parameter takes undef where the call is written, and a wrong value is the method's to fault (D386).
use v5.42;
use experimental "class";
class C { method n(Int $n //= 5) returns Int { return $n; } }
my C $c = C->new;
my $s = "x";
say $c->n(undef);
say $c->n($s);
