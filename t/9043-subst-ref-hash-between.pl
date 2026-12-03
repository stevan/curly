# kind: refused
# perl takes the # hard after the pattern for the replacement's delimiter (T937).
use v5.42;
my $s = "ab";
$s =~ s{a}#X#;
say $s;
