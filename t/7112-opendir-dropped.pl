# D404, D282: a directory's handle nothing holds is closed by a collection: more than the 256 that may be open at once.
use v5.42;
my $n = 0;
for my $i (1 .. 600) {
    opendir(my $dh, ".") or die "no more at $i\n";
    my $first = readdir($dh);
    $n++ if defined($first);
}
say $n;
sub first_name($d) {
    opendir(my $dh, $d) or die "no $d\n";
    return scalar(readdir($dh));
}
my $k = 0;
for my $i (1 .. 300) {
    $k++ if length(first_name(".")) > 0;
}
say $k;
