# kind: refused
# What is in a container waits for 25b (D372).
use v5.42;
sub f(Int @rest) { return 1; }
