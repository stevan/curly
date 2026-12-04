# D401: a test where a truth is wanted: if, unless, !, ? :, and, or, //; and where a number or a string is.
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
mk("a.txt", "hello\n");
say "there" if -e "a.txt";
say "gone" unless -e "nope";
say "not" if !-e "nope";
say -e "a.txt" ? "y" : "n";
say -d "a.txt" ? "y" : "n";
say "both" if -e "a.txt" && -f "a.txt";
say "either" if -e "nope" || -e "a.txt";
say -e "nope" // "undef";
say -d "a.txt" // "undef";
say "[", -d "a.txt", "]";
say -e "a.txt" == 1 ? "one" : "other";
say -e "a.txt" eq "1" ? "1" : "other";
say((-e "a.txt") + 1);
say length(-d "a.txt");
say defined(-e "nope") ? "defined" : "undef";
say defined(-d "a.txt") ? "defined" : "undef";
my @r = (-e "a.txt", -f "a.txt", -s "a.txt");
say "@r";
my %h = (there => -e "a.txt");
say $h{there};
if (-e "a.txt") {
    say "block";
}
elsif (-e "nope") {
    say "never";
}
