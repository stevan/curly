# kind: same
# A loop of substr, index and rindex over a UTF-8 string of about 2,000
# characters, forwards, backwards and over two strings in turn: what each
# gives is the same as when every index walked from the start (D322, review
# R6, the character cursor). A checksum is printed, not a time.
use v5.42;
use utf8;
use open ':std', ':encoding(UTF-8)';
my @pieces = ("a", "é", "☺", "😀", "ß", "z");
my $x = 11;
sub next_r ($m) { $x = ($x * 1103515245 + 12345) % 2147483648; return int($x / 65536) % $m; }
my $s = "";
for my $i (1 .. 2000) { $s .= $pieces[next_r(6)]; }
my $t = "z" x 40 . "é☺" x 300;
my $n = length($s);
my $m = length($t);
my $sum = 0;
my $count = 0;
for my $i (0 .. $n - 1) {
    $sum = ($sum * 31 + ord(substr($s, $i, 1)) + index($s, "😀", $i) + rindex($s, "é", $i)) % 1000003;
    $count++;
}
for my $i (reverse 0 .. $n - 1) {
    $sum = ($sum * 31 + ord(substr($s, $i, 1)) + length(substr($s, $i, 3))) % 1000003;
    $count++;
}
for my $i (0 .. $m - 1) {
    $sum = ($sum * 31 + ord(substr($s, $i, 1)) + ord(substr($t, $m - 1 - $i, 1)) + index($t, "☺", $i) + rindex($s, "ß", $n - $i)) % 1000003;
    $count++;
}
say "$n $m $count $sum";
say substr($s, 0, 5), " ", substr($s, -5), " ", substr($t, 38, 4);
