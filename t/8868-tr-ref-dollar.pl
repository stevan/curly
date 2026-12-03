# kind: refused
# perl takes $ and x for two characters (T902).
use v5.42;
my $s = "ab";
$s =~ tr/$x/QX/;
