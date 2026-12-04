use v5.42;
use experimental "class";
class P { field Int $n :param :reader = 7; field $y :param = 0; }
my @extra = (y => 1);
my %h = (n => 3);
say P->new(@extra, n => 4)->n;
say P->new(%h)->n;
