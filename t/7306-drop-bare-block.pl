# kind: fault
# T700: of a bare block.
use v5.42;
{
    open(my $o, ">", "f.txt") or die "no\n";
    print $o "in block\n";
}
open(my $r, "<", "f.txt") or die "no\n";
