# bench: micro
# sizes: 100000 200000 400000
# Arrays: push and pop, shift and unshift as a queue, indexing, and
# sorts by number and by string, with reverse.
use v5.42;

my $n = 0 + (shift(@ARGV) // 1000);
my @a;
my $x = 1;
for my $i (1 .. $n) {
    $x = ($x * 48271) % 2147483647;
    push @a, $x % 100000;
}
my @q = (1);
my $sum = 0;
for my $i (1 .. $n) {
    my $v = shift @q;
    $sum = ($sum + $v * $i) % 1000003;
    push @q, $v + 1, $v + 2 if @q < 50;
    unshift @q, $a[$i - 1] if $i % 7 == 0;
}
my @by_num = sort { $a <=> $b } @a;
my @by_str = reverse sort @a;
my $mid = int($n / 2);
say $sum, " ", $by_num[0], " ", $by_num[$mid], " ", $by_num[-1], " ", $by_str[0], " ", $by_str[-1];
