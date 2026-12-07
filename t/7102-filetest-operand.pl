# D400: a named unary operator: its operand is all that binds tighter; brackets round the test end it; a comparison follows it.
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
mk("a.txt", "hello\n");
mk("b", "");
my $n = "a.txt";
my %h = (f => "a.txt");
my @a = ("a.txt", "b");
my $r = { f => "b" };
say -e "a" . ".txt" ? "y" : "n";
say -s $n > 3 ? "big" : "small";
say -s $n == 6 ? "six" : "other";
say((-s $n) + 1);
say -e($n) ? "y" : "n";
say -e ($n) ? "y" : "n";
say -e $h{f} ? "y" : "n";
say -e $a[1] ? "y" : "n";
say -z $r->{f} ? "y" : "n";
say -e lc("A.TXT") ? "y" : "n";
say -e join(".", "a", "txt") ? "y" : "n";
say -s $n < -s "b" ? "less" : "more";
say -s $n <=> -s $a[1];
say "ok" if -e $n and -z "b";
say 0 + -s $n;
my $size = -s $n;
say $size * 2;
say((-e "a.txt") x 3);
say "-e" . "x";
