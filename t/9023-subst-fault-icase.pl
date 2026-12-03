# kind: fault
# D230: /i on a string with a character past ASCII; perl folds by Unicode's tables.
use v5.42;
use utf8;
use open ":std", ":encoding(UTF-8)";
my $s = "café";
$s =~ s/C/x/i;
say $s;
