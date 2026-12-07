# kind: fault
# T700: a handle a hash held, its key deleted.
use v5.42;
my %h;
{
    open(my $o, ">", "f.txt") or die "no\n";
    $h{out} = $o;
}
print { $h{out} } "in hash\n";
delete $h{out};
open(my $r, "<", "f.txt") or die "no\n";
