# kind: fault
# T993: a child that holds its parent. perl: size 0.
use v5.42;
use experimental 'class';
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
class Kid {
    field $fh :param;
    field $up :param;
}
class Top {
    field @kids;
    method add($h) { push @kids, Kid->new(fh => $h, up => $self); return 1; }
}
sub w() {
    my $o = Top->new;
    $o->add(mk("f"));
    return 1;
}
w();
my $n = -s "f";
say "size $n";
