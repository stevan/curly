# kind: refused
# No type inside a type yet (D379).
use v5.42;
sub f(HashRef[ArrayRef[Str]] $h) { return 1; }
