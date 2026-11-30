# bench: micro
# sizes: 500000 1000000 2000000
# Queues: an array of the size drained from full with shift, one built
# with unshift and drained with pop, and a ring of a thousand turned the
# size times with shift and push. (array.pl's queue stays short, and so
# never showed that shift moved everything behind it: T786.)
use v5.42;

my $n = 0 + (shift(@ARGV) // 1000);
my @q = (1 .. $n);
my $s = 0;
while (@q) {
    my $v = shift @q;
    $s = ($s * 31 + $v) % 1000003;
}
my @u;
unshift @u, $_ % 97 for 1 .. $n;
my $t = 0;
while (@u) {
    $t = ($t * 7 + pop @u) % 1000003;
}
my @ring = (1 .. 1000);
for my $i (1 .. $n) {
    my $v = shift @ring;
    push @ring, ($v * 7 + $i) % 1000;
}
say "$s $t ", scalar(@ring), " $ring[0] $ring[-1]";
