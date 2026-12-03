# T903: under /c the table takes what the search list does not hold: one character for them all, deleted, squeezed, or counted.
use v5.42;
my $s = "a1!b";
$s =~ tr/a-z/_/c;
say $s;
$s = "a12b";
$s =~ tr/a-z/_/cs;
say $s;
$s = "a1b2";
$s =~ tr/a-zA-Z//cd;
say $s;
$s = "a--b..c";
$s =~ tr/a-z//cs;
say $s;
$s = "abc12";
my $n = ($s =~ tr/a-c//c);
say $n;
