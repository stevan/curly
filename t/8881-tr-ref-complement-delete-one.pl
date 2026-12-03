# kind: refused
# perl makes U+0000 '_' and deletes the rest: 'ab' for 'a1!b' (T913).
use v5.42;
my $s = "ab";
$s =~ tr/a-z/_/cd;
