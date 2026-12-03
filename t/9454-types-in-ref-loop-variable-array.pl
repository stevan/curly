# kind: refused
# A loop's variable is a scalar.
use v5.42;
for my Int @a (1, 2) { }
