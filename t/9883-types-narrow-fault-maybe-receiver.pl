# kind: fault
# A Maybe[C] receiver nothing tested is still the fault it was (D387).
use v5.42;
use experimental "class";
class Node { method v() returns Int { return 1; } }
sub get(Maybe[Node] $n) returns Int { return $n->v; }
say get(Node->new);
say get(undef);
