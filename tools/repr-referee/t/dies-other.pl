use v5.42;
use experimental "class";
# dies: Cannot invoke a method of "S" on an instance of "T"
class S :repr(ARRAY) { method m { 1 } }
class T :repr(ARRAY) { }
S::m(T->new);
