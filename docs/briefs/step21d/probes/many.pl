use v5.42;
my $n = 0;
for my $i (1 .. 400) {
    my $h = { };
    $h->{self} = $h;
    if (open(my $fh, "<", "/dev/null")) {
        $h->{fh} = $fh;
        $n++;
    }
}
say $n;
