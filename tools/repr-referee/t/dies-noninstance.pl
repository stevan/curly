use v5.42;
use experimental "class";
# dies: Cannot invoke method "m" on a non-instance
class S :repr(ARRAY) { method m { 1 } }
S->m;
