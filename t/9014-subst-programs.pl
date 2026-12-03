# D352 to D355: the lines a Perl programmer writes: a template, trimming, words capitalised, a CSV line, counting.
use v5.42;
my %kv;
for my $pair (split /;/, "x=1;y=2") {
    my ($k, $v) = split /=/, $pair;
    $kv{$k} = $v;
}
my $tmpl = "x is {x}, y is {y}";
$tmpl =~ s/\{(\w+)\}/$kv{$1}/g;
say $tmpl;
my @lines = ("  a b  ", "c   ");
for my $l (@lines) {
    (my $t = $l) =~ s/^\s+|\s+$//g;
    say "[$t]";
}
my $title = "the quick brown fox";
$title =~ s/\b(\w)/\U$1/g;
say $title;
my $csv = 'a, "b",c ,  d';
(my $clean = $csv) =~ s/\s*,\s*/,/g;
$clean =~ s/"//g;
say $clean;
my $text = "one two two three three three";
my %count;
(my $w = $text) =~ s/(\w+)/$count{$1}++/ge;
say join(", ", map { "$_=$count{$_}" } sort keys %count);
my $snake = "someVariableName";
$snake =~ s/([A-Z])/_\l$1/g;
say $snake;
(my $file = "report.txt") =~ s/\.txt$/.csv/;
say $file;
