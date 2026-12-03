# kind: refused
# perl skips the blank and takes the slash for the delimiter.
use v5.42;
my $s = "ab";
$s =~ tr /a/b/;
