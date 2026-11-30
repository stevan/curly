# kind: refused
# perl lets the first parameter be assigned; it is read-only, as $self is (D323).
use v5.42;
use experimental 'class';
class P { sub of ($class) { $class = 'Q'; return $class } }
say P->of;
