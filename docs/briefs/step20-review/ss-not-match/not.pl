use v5.42;
# !~ with s///: the substitution is made, and the value is its negation.
my $s = "abc";
my $r = ($s !~ s/a/X/);
say "[$r] $s";                       # [] Xbc
$r = ($s !~ s/q/X/);
say "[$r] $s";                       # [1] Xbc
