# D359, T923: where one value is wanted, how many values; in a test; from a sub, by its caller.
use v5.42;
my $n = split /,/, "a,b,c";
say $n;
$n = split /,/, "a,b,,,";
say $n;
$n = split /,/, "a,b,,,", -1;
say $n;
$n = split //, "";
say $n;
say "some" if split /,/, "a";
say "none" unless split /,/, "";
sub parts ($s) {
    return split /,/, $s;
}
my $c = parts("a,b,c");
my @p = parts("a,b");
say "$c @p";
sub pick ($k, $s) {
    return $k ? split(/,/, $s) : ();
}
my @q = pick(1, "x,y");
my $m = pick(1, "x,y,z");
say "@q $m";
my $words = split ' ', "  one two three ";
say $words;
