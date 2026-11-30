# bench: micro
# sizes: 200000 400000 800000
# A hash: stores under string keys, lookups, exists, delete of every
# third, and the keys in order at the end.
use v5.42;

my $n = 0 + (shift(@ARGV) // 1000);
my %h;
for my $i (1 .. $n) {
    $h{"key$i"} = $i * 3;
}
my $t = 0;
for my $i (1 .. $n) {
    $t += $h{"key$i"};
    $t -= 1 if exists $h{"nokey$i"};
}
for (my $i = 3; $i <= $n; $i += 3) {
    delete $h{"key$i"};
}
my @k = sort keys %h;
say $t, " ", scalar(@k), " ", $k[0], " ", $k[-1];
