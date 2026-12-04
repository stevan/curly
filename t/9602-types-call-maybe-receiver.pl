# A Maybe[C] receiver is called as a C (D387).
use v5.42;
use experimental "class";
class Node {
    field Int $value :param :reader;
    field Maybe[Node] $next :param :reader = undef;
    method total() returns Int {
        my Int $rest = defined($next) ? $next->total : 0;
        return $value + $rest;
    }
}
my Node $list = Node->new(value => 1, next => Node->new(value => 2, next => Node->new(value => 3)));
my Maybe[Node] $at = $list;
my Int $sum = 0;
while (defined($at)) {
    my Int $v = $at->value;
    $sum += $v;
    $at = $at->next;
}
say $sum, " ", $list->total;
