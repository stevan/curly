use v5.42;
use experimental "class";
# dies: takes one code reference
class S :repr(CODE) { }
S->new([]);
