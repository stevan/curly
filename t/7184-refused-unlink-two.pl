# kind: refused
# perl removes both, and gives 2.
use v5.42;
say unlink("a", "b");
