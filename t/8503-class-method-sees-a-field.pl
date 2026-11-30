# kind: refused
# perl does not compile a field in a sub of a class: "Field $n is not accessible outside a method" (D323).
use v5.42;
use experimental 'class';
class P { field $n = 1; sub of ($class) { return $n } }
