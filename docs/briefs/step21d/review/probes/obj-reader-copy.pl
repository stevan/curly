use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
class Node {
    field $fh :param :reader;
    field @kids :reader;
    method go() { push(@kids, $self); return 1; }
}
sub w() {
    my $o = Node->new(fh => mk("f"));
    $o->go();
    my @k = $o->kids();
    return scalar(@k);
}
w();
my $n = -s "f";
say "size $n";
