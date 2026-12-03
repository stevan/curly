# kind: refused
# A Bool is no Int, though it adds as one (D47).
use v5.42;
my Int $n = !0;
