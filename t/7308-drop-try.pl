# kind: fault
# T700: of a try that ended.
use v5.42;
try {
    open(my $o, ">", "f.txt") or die "no\n";
    print $o "in try\n";
} catch ($e) {
    print "caught $e";
}
open(my $r, "<", "f.txt") or die "no\n";
