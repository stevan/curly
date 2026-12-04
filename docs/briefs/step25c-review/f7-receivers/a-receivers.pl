use v5.42;
use experimental "class";
class Node { field Int $value :param :reader; field Maybe[Node] $next :param :reader = undef; method side { return "s" } }
sub make() returns Node { return Node->new(value => 5) }
my Node @nodes = (Node->new(value => 1));
my Maybe[Node] $m = Node->new(value => 2, next => Node->new(value => 3));
my Int $i1 = $nodes[0]->value;
my Int $i2 = make()->value;
my Int $i3 = ($m // make())->value;
my Int $i4 = $m->next->value;
my Int $i5 = (1 ? $m : make())->value;
my Int $i6 = (shift @nodes)->value;
say "$i1 $i2 $i3 $i4 $i5 $i6";
my Int $n = 5;
my ArrayRef $r = [];
say $nodes[3]->value;
