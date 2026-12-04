# env: CURLY_GC_STRESS=0
# D404, D282: and a directory's, when the system says too many are open.
use v5.42;
my $n = 0;
for my $i (1 .. 600) {
    opendir(my $dh, ".") or die "no more at $i\n";
    $n++;
}
say $n;
