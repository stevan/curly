# kind: refused
# perl does not compile __CLASS__ in a sub of a class (D323).
use v5.42;
use experimental 'class';
class P { sub of ($class) { return __CLASS__ } }
