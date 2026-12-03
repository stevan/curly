# kind: refused
# perl warns: Useless use of non-destructive substitution (s///r) in void context (T921).
use v5.42;
my $s = "ab";
$s =~ s/a/X/r;
