# kind: refused
# A role-typed receiver has what the role gives or requires (D384).
use v5.42;
use experimental "class";
role Named { method name returns Str; }
class Rock :does(Named) {
    method name() returns Str { return "r"; }
    method weight() { return 9; }
}
my Named $n = Rock->new;
say $n->weight;
