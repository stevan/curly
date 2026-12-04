# kind: refused
# A requirement's return is a call's type through the role (D388).
use v5.42;
use experimental "class";
role Named { method name returns Str; }
class Rock :does(Named) { method name() returns Str { return "r"; } }
my Named $n = Rock->new;
my Int $k = $n->name;
