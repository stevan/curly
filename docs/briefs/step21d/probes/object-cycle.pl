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
    method tie() { $me = $self; return 1; }
}
sub w() {
    my $o = Node->new(fh => mk("f"));
    $o->tie();
    return 1;
}
w();
my $n = -s "f";
say "size $n";
