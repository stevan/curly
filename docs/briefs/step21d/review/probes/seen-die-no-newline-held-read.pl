use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w() {
    open(my $o, ">", "f") or die "no\n";
    print $o "a\nb\n";
    close($o);
    open(my $fh, "<", "f") or die "no\n";
    my $l = <$fh>;
    my $h = { fh => $fh };
    $h->{self} = $h;
    return 1;
}
w();
die "stop";
