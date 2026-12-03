# T911: a tr that is not a count makes its place a string, changed or not; a count and a copy leave it as it is.
use v5.42;
my $x = 1/3;
$x =~ tr/z/y/;
say $x * 3;
my $d = 1/3;
$d =~ tr/z//d;
say $d * 3;
my $c = 1/3;
my $n = ($c =~ tr/3//);
say $c * 3, " $n";
my $r = 1/3;
my $k = $r =~ tr/3/4/r;
say $r * 3, " $k";
my $m = 121;
$m =~ tr/1/9/;
say $m + 1;
