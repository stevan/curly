use v5.42;
use experimental "class";
sub mk($n) {
    open(my $fh, ">", $n) or die "no $n\n";
    print $fh "hello";
    return $fh;
}
for my $i (1 .. 2) {
    try { die { fh => mk("f") } if $i == 1; } catch ($e) {
        next;
    }
    my $n = -s "f";
    say "size $n";
}
