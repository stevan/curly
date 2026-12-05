use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my @subs;
    for my $i (1 .. 3) {
        my $fh = $i == 2 ? mk("f") : undef;
        my $me;
        $me = sub () { my $x = $me; return $fh; };
        push(@subs, $me);
    }
    return 1;
}
w();
my $n = -s "f";
say "size $n";
