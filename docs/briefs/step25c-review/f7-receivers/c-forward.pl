use v5.42;
use experimental "class";
my Shape $s = Shape->new;
my Int $n = $s->area;
say $n;
class Shape { method area returns Int { return 4 } }
