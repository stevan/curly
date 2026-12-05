use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
sub w($n, $text) {
    open(my $fh, ">>", $n) or die "no\n";
    print $fh $text;
    my $h = { fh => $fh };
    $h->{self} = $h;
    return 1;
}
w("f", "one");
w("g", "two");
say "done";
