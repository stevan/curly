use v5.42;
use experimental "class";
class Node {
    field Maybe[Int] $next :param = undef;
    method get() returns Int {
        return 0 unless defined $next;
        return $next;
    }
}
say Node->new(next => 4)->get;
