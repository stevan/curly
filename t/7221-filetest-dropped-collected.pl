# env: CURLY_GC_STRESS=0
# D402: a handle nothing holds is closed by a collection made for the test, where none has run: the knob is off.
use v5.42;
sub w($n) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f "hello";
    return 1;
}
w("a");
say -s "a";
w("b");
say -z "b" ? "empty" : "written";
