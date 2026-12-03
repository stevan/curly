# T896, D359: a tr is worth how many characters it took, an Int, 0 for none; one value where a list is wanted; from a sub, in a test.
use v5.42;
my $s = "abc";
say "[" . ($s =~ tr/x//) . "]";
my @l = ($s =~ tr/a/z/);
say scalar(@l), " $l[0] $s";
sub vowels ($w) {
    return $w =~ tr/aeiou//;
}
say vowels("education");
if ($s =~ tr/z//) {
    say "has a z";
}
say(($s =~ tr/q//) ? "q" : "no q");
my @n = map { $_ =~ tr/a-z// } ("ab", "c", "");
say "@n";
my $total = 0;
$total += ($_ =~ tr/,//) for ("a,b", "c,d,e");
say $total;
