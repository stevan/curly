use v5.42;
use experimental "class";
class Node { method value { return 1 } }
my Int $n = 5;
say $n->value;
