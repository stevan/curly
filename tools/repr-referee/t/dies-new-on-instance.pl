use v5.42;
use experimental "class";
# dies: new is called on a class's name
class S :repr(ARRAY) { }
S->new->new;
