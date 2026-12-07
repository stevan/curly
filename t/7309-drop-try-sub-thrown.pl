# kind: fault
# T700: a handle a sub was given, which died.
use v5.42;
sub thrower($h) {
    print $h "from sub\n";
    die "deep\n";
}
try {
    open(my $o, ">", "f.txt") or die "no\n";
    thrower($o);
} catch ($e) {
    print "caught $e";
}
open(my $r, "<", "f.txt") or die "no\n";
