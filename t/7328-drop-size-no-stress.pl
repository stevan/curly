# kind: fault
# env: CURLY_GC_STRESS=0
# D413, D402: with no collection at every allocation, the one the test asks for is the one that finds the handle dropped (and not D402's fault, of a file still open).
use v5.42;
sub w($n) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f "hello";
    return 1;
}
w("a");
say -s "a";
