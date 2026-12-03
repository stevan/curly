# kind: refused
# x || y is y when x is false, so undef comes only from the right (T958).
use v5.42;
my Str @names = ("a");
my Str $n = $names[1] || $names[2];
