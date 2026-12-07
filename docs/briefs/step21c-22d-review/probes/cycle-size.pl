use v5.42;
# a handle held only by a cycle: perl never frees it, so nothing is flushed until the program ends
sub w {
    open(my $fh, '>', "cyc.txt") or die "open\n";
    my $h = { fh => $fh };
    $h->{self} = $h;
    print {$fh} "hello";
    return;
}
w();
my $n = -s "cyc.txt";
say "size $n";
say -z "cyc.txt" ? "empty" : "not empty";
