# D358: the lists in brackets, any two of the four, blanks and a newline between; a backslash before the delimiter.
use v5.42;
my $s = "abc";
$s =~ tr{a-c}{A-C};
say $s;
$s = "abc";
$s =~ tr[a-c] [A-C];
say $s;
$s = "abc";
$s =~ tr(a-c)
    <x-z>;
say $s;
$s = "a/b";
$s =~ tr/\//|/;
say $s;
$s = "a}b";
$s =~ tr{\}}{)};
say $s;
$s = "a{b}c";
$s =~ tr{{}}{()};
say $s;
