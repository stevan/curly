# kind: fault
# By hand (step 21b, T700; D276): a call's argument, kept in a temporary of the caller's, holds the handle while the
# sub runs, so the sub's open is the fault: a frame in a call keeps the temporaries its statement has made.
use v5.42;
sub make() {
    open(my $w, '>', 'f.txt') or die "no\n";
    print $w "made\n";
    return $w;
}
sub reader($h, $s) {
    say "reading for $s";
    open(my $r, '<', 'f.txt') or die "no\n";
    return;
}
reader(make(), "the argument");
say "not reached";
