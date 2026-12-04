# kind: refused
# A Bool is beside Str, not under it (D366).
use v5.42;
my Str $s = (1 == 1);
