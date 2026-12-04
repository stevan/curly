# The same, the read where one value is wanted: under the broken copy this
# is internal:, as D397 says.
use v5.42;
sub f(Maybe[Int] $m, $c) {
    if (defined $m || $c) {
        my Int $n = $m;
        say defined $n ? "def" : "undef";
    }
    return 0;
}
f(undef, 1);
