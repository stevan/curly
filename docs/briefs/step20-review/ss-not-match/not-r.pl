use v5.42;
# !~ with s///r: perl does not compile it.
my $s = "abc";
my $r = ($s !~ s/a/X/r);
say "[$r] $s";
