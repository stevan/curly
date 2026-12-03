# kind: refused
# A default is held to its parameter's type.
use v5.42;
sub f(Int $n = "none") { return $n; }
