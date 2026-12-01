use v5.42;
use experimental "class";
# dies: takes one value, not 2
class S :repr(SCALAR) { }
S->new(1, 2);
