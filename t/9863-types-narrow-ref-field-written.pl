# kind: refused
# A field a method writes is a field still: not narrowed, and not said to be a variable a sub writes (D392).
use v5.42;
use experimental "class";
class Node {
    field Maybe[Int] $v :param = undef;
    method clear() { $v = undef; return 1; }
    method get() returns Int {
        if (defined $v) { my Int $n = $v; return $n; }
        return 0;
    }
}
