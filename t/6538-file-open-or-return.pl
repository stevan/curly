# perl returns 0 when the file does not open. Refused at step 21b (D274); since the merge with
# main, `open(...) or return` is D260's, and in (D290).
use v5.42;
sub f() {
    open(my $fh, '<', 'in.txt') or return 0;
    return 1;
}
say f();
