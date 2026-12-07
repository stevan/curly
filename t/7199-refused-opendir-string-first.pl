# kind: refused
# perl opens a handle named x.
use v5.42;
opendir("x", ".");
