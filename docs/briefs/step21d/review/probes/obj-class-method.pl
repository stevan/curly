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
    sub make($class, $n) { my $o = $class->new(fh => mk($n)); $o->go(); return 1; }
    method go() { $me = $self; return 1; }
}
Node->make("f");
my $n = -s "f";
say "size $n";
