use v5.42;
use experimental "class"; class Node { field Maybe[Node] $next :param = undef; method clear() { $next = undef; } method probe() { if (defined $next) { $self->clear; return defined($next) ? "still" : "gone"; } return "none"; } } say Node->new(next => Node->new)->probe;
