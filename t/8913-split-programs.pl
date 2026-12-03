# D356, D357: the lines a Perl programmer writes: a key and a value, words, characters, a line of fields.
use v5.42;
my %conf;
for my $line ("name = Ada", "lang=Perl", "year =1815") {
    my ($k, $v) = split /\s*=\s*/, $line;
    $conf{$k} = $v;
}
say join(", ", map { "$_=$conf{$_}" } sort keys %conf);
my $text = "the quick brown fox jumps";
my @words = split ' ', $text;
say scalar(@words), " words, longest: ", (sort { length($b) <=> length($a) || $a cmp $b } @words)[0];
my %seen;
$seen{$_}++ for split //, "mississippi";
say join("", map { "$_$seen{$_}" } sort keys %seen);
my ($date, $time) = split ' ', "2026-12-03 10:31:22";
my ($y, $mo, $d) = split /-/, $date;
my ($h, $mi) = split /:/, $time;
say "$d/$mo/$y $h:$mi";
my @row = split /,/, "1,,3,", -1;
say scalar(@row);
