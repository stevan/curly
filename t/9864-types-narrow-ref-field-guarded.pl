# kind: refused
# A field after a guard of it: the refusal says what a field is (D392).
use v5.42;
use experimental "class";
class Node {
    field Maybe[Int] $next :param = undef;
    method get() returns Int {
        return 0 unless defined $next;
        return $next;
    }
}
