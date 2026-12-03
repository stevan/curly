# T907: a character given twice takes its first place; a short replacement repeats its last.
use v5.42;
my $s = "abc";
$s =~ tr/a-cb/xyzw/;
say $s;
$s = "aa";
$s =~ tr/aa/xy/;
say $s;
$s = "abcde";
$s =~ tr/a-e/12/;
say $s;
$s = "abcabc";
$s =~ tr/abc/x/;
say $s;
