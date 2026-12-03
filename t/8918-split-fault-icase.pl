# kind: fault
# D230: split under /i of a string with a character past ASCII; perl folds by Unicode's tables.
use v5.42;
use utf8;
use open ":std", ":encoding(UTF-8)";
my @f = split /k/i, "ak\x{212A}b";
say scalar(@f);
