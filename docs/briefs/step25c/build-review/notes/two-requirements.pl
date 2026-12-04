use v5.42;
use experimental "class";
# Two requirements of one name, each with a type: refused in T826's words,
# "required and defined", and nothing here is defined.
role R { method name returns Str; method name returns Int; }
class P :does(R) { method name() returns Int { return 1 } }
say P->new->name;
