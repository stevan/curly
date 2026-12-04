# kind: refused
# No type inside a type yet: a value is no typed reference (D379).
use v5.42;
sub f(HashRef[Str] @rest) { return 1; }
