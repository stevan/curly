# kind: refused
# perl does not compile it: Too many arguments for mkdir.
use v5.42;
mkdir("a", 0o700, 1);
