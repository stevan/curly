use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my @l = map { my $h = { k => $_, fh => $_ == 2 ? mk("f") : undef }; $h->{self} = $h; $h } (3, 2, 1);
    my @s = sort { $a->{k} <=> $b->{k} } @l;
    return scalar(@s);
}
w();
my $n = -s "f";
say "size $n";
