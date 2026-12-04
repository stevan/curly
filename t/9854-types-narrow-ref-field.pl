# kind: refused
# A field is not narrowed: any method may write it (D392).
use v5.42;
use experimental "class";
class Node {
    field Maybe[Int] $v :param = undef;
    method get() returns Int {
        if (defined $v) { my Int $n = $v; return $n; }
        return 0;
    }
}
