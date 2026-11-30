# bench: micro
# sizes: 1000000 2000000 4000000
# Appending to one string with .=, the way a Perl program builds its
# output, then a checksum over it with substr.
use v5.42;

my $n = 0 + (shift(@ARGV) // 1000);
my $s = "";
for my $i (1 .. $n) {
    $s .= "x$i,";
}
my $sum = 0;
for (my $i = 0; $i < length($s); $i += 997) {
    $sum = ($sum * 31 + ord(substr($s, $i, 1))) % 1000003;
}
say length($s), " ", $sum;
