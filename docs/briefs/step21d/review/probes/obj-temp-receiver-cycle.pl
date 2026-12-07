use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
class Node {
    field $fh :param;
    field $me;
    method go() { $me = $self; return 1; }
}
Node->new(fh => mk("f"))->go();
my $n = -s "f";
say "size $n";
