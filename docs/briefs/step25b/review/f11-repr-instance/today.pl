use v5.42;
use experimental "class";
# As built: an instance of a :repr(ARRAY) class is an ArrayRef to 25a.
class S :repr(ARRAY) { method add($x) { push @$self, $x; return } }
my S $s = S->new(1, 2);
my ArrayRef $q = $s;
$s->add("x");
say ref($q), " ", scalar(@$q);
