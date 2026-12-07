# kind: fault
# T700: of an else's.
use v5.42;
my $n = 2;
if ($n > 5) {
    say "x";
} else {
    open(my $o, ">", "f.txt") or die "no\n";
    print $o "in else\n";
}
open(my $r, "<", "f.txt") or die "no\n";
