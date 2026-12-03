# kind: refused
# perl does not compile it: Can't modify transliteration (tr///).
use v5.42;
my $s = "ab";
my $n = ($s =~ tr/a/b/r =~ tr/b/c/);
