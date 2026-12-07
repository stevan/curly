# kind: fault
# T700: popped.
use v5.42;
my @more;
{
    open(my $o, ">", "f.txt") or die "no\n";
    push @more, $o;
}
print { $more[0] } "popped\n";
pop @more;
open(my $r, "<", "f.txt") or die "no\n";
