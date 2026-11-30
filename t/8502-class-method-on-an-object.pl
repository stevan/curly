# kind: refused
# perl hands the object to a class method called on one (D323): refused.
use v5.42;
use experimental 'class';
class P { sub of ($class) { return 1 } }
my $p = P->new;
say $p->of;
