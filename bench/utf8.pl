# bench: micro
# sizes: 100000 200000 400000
# A string of UTF-8 characters walked in order with substr, index and
# rindex (D322's character cursor), and built with join.
use v5.42;
use utf8;
use open ':std', ':encoding(UTF-8)';

my $n = 0 + (shift(@ARGV) // 1000);
my @pieces = ("a", "é", "☺", "😀", "ß", "z", "q", "ж");
my $x = 7;
my @chars;
for my $i (1 .. $n) {
    $x = ($x * 1103515245 + 12345) % 2147483648;
    push @chars, $pieces[int($x / 65536) % 8];
}
my $s = join "", @chars;
my $len = length($s);
my $sum = 0;
for (my $i = 0; $i < $len; $i++) {
    my $c = substr($s, $i, 1);
    $sum = ($sum * 31 + ord($c)) % 1000003;
    $sum = ($sum + index($s, "😀", $i)) % 1000003 if $i % 64 == 0;
}
say $len, " ", $sum, " ", rindex($s, "ж"), " ", index($s, "жж");
