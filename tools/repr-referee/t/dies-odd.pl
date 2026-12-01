use v5.42;
use experimental "class";
# dies: odd number of values
class R :repr(HASH) { }
R->new(1, 2, 3);
