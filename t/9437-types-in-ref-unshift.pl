# kind: refused
# A plain value unshifted where it cannot go (D379).
use v5.42;
my Num @a;
unshift @a, true;
