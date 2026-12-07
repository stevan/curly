use v5.42;
sub w() {
    if (open(my $fh, ">", "f")) {
        print $fh "hello";
    }
    return 1;
}
w();
my $n = -s "f";
say "size $n";
