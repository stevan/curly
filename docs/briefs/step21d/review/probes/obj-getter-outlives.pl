use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
class Node {
    field $fh :param;
    field $k = 3;
    method go() { return sub () { return $k; }; }
}
sub w() {
    my $o = Node->new(fh => mk("f"));
    my $c = $o->go();
    $o = undef;
    my $n = -s "f";
    say "size $n";
    return $c->();
}
w();
