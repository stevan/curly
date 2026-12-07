# kind: refused
# perl does not compile it: Too many arguments for opendir.
use v5.42;
opendir(my $d, ".", 1);
