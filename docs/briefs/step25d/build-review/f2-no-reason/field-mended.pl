use v5.42;
use experimental "class";
class Node {
    field Maybe[Int] $next :param = undef;
    method get() returns Int {
        my Maybe[Int] $n = $next;
        return 0 unless defined $n;
        return $n;
    }
}
say Node->new(next => 4)->get, Node->new->get;
