# kind: refused
# perl takes @ for the character.
use v5.42;
my $s = "ab";
$s =~ tr/a/@/;
