use v5.42;
use experimental "class";
class P { field Int $n :param :reader //= 5; field Str $s :param :reader ||= "dflt"; }
my $p = P->new(n => undef, s => 0);
say $p->n, " ", $p->s;
my $q = P->new(n => undef, s => "");
say $q->n, " ", $q->s;
