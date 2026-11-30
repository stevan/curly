# kind: fault
# By hand (step 21b, T700; D276): the caller's variable holds the handle while the sub runs, so the sub's open is the
# fault: a frame in a call keeps every variable in scope.
use v5.42;
sub reader() {
    open(my $r, '<', 'f.txt') or die "no\n";
    return;
}
for my $i (1 .. 2) {
    open(my $w, '>', 'f.txt') or die "no\n";
    print $w "$i\n";
    say "before $i";
    reader();
    say "not reached";
}
