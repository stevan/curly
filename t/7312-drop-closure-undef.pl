# kind: fault
# T700: a closure set to undef, and its block ended.
use v5.42;
{
    open(my $o, ">", "f.txt") or die "no\n";
    my $w = sub () { print $o "dropped\n"; return; };
    $w->();
    $w = undef;
}
open(my $r, "<", "f.txt") or die "no\n";
