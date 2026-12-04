# A value that is a field's name is a value: the pairs are counted from the first (D386).
use v5.42;
use experimental "class";
class P {
    field Str $kind :param :reader;
    field Int $n :param :reader;
}
my $p = P->new(kind => "n", n => 5);
say $p->kind, " ", $p->n;
