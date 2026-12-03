# kind: refused
# perl warns: Useless use of non-destructive transliteration (tr///r) in void context (T921).
use v5.42;
my $s = "ab";
$s =~ tr/a/b/r;
