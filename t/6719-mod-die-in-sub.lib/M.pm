use v5.42;
package M;
try {
    die "caught\n";
}
catch ($e) {
    print "M: $e";
}
sub f() {
    die "from f";
}
