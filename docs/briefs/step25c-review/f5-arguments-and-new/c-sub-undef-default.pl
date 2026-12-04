use v5.42;
use experimental "class";
sub f(Int $x //= 5) { return $x }
say f(undef);
class P { method m(Int $x //= 5) { return $x } method k(Str $s ||= "d") { return $s } }
my $p = P->new;
say $p->m(undef);
say $p->k(false);
