use v5.42;
sub w() {
    open(my $fh, ">", "f") or die "no\n";
    my $h = { fh => $fh };
    $h->{self} = $h;
    print $fh "hello";
    return 1;
}
w();
say "done";
