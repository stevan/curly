# kind: fault
# T700: a handle a loop's variable was.
use v5.42;
{
    open(my $o, ">", "f.txt") or die "no\n";
    for my $h ($o) {
        print $h "foreach\n";
    }
}
open(my $r, "<", "f.txt") or die "no\n";
