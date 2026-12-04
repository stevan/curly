# kind: refused
# A line read is undef at the end (T953).
use v5.42;
my Str $line = <STDIN>;
