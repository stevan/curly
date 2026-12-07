# kind: fault
# T700: a handle an array held, the array emptied.
use v5.42;
my @fhs;
{
    open(my $o, ">", "f.txt") or die "no\n";
    push @fhs, $o;
}
print { $fhs[0] } "in array\n";
@fhs = ();
open(my $r, "<", "f.txt") or die "no\n";
