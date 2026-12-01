use v5.42;
use experimental "class";
# dies: "a" twice
class R :repr(HASH) { }
R->new(a => 1, a => 2);
