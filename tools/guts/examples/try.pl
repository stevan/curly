use v5.42;
sub check ($n) {
    die "too big\n" if $n > 5;
    return $n;
}
try        { say check(9); }
catch ($e) { print "caught: $e"; }
