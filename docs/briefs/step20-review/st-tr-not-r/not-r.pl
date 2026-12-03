use v5.42;
my $s = "abc";
say $s !~ tr/a/b/r;     # perl: Using !~ with tr///r doesn't make sense (does not compile)
