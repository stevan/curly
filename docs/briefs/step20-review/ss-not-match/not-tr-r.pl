use v5.42;
# !~ with tr///r: nor this.
my $s = "abc";
my $r = ($s !~ tr/a/X/r);
say "[$r] $s";
