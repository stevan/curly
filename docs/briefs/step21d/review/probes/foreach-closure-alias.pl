use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    my @l = ({ fh => mk("f") });
    my @subs;
    for my $h (@l) { push(@subs, sub () { return $h; }); }
    $l[0] = undef;
    my $n = -s "f";
    say "size $n";
    return scalar(@subs);
}
w();
