# bench: micro
# sizes: 300000 600000 1200000
# Files: a file of lines written with print to a handle, read back a
# line at a time with chomp, and a sum over the fields.
use v5.42;

my $n = 0 + (shift(@ARGV) // 1000);
my $file = "bench-io.txt";
open(my $out, ">", $file) or die "can't write $file: $!\n";
for my $i (1 .. $n) {
    print $out "line $i of $n: ", $i * 17 % 1000, "\n";
}
close($out) or die "can't close $file: $!\n";
open(my $in, "<", $file) or die "can't read $file: $!\n";
my ($lines, $sum, $chars) = (0, 0, 0);
while (my $line = <$in>) {
    chomp $line;
    $lines++;
    $chars += length($line);
    $sum += 0 + substr($line, rindex($line, " ") + 1);
}
close($in);
say "$lines $sum $chars";
