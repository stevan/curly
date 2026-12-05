use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
class Node {
    field $fh :param = undef;
    field $other :param = undef;
    method link($o) { $other = $o; return 1; }
}
sub w() {
    my $x = Node->new();
    $x->link($x);
    my $y = Node->new(fh => mk("f"), other => $x);
    return 1;
}
w();
my $n = -s "f";
say "size $n";
