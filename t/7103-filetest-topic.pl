# D400, D330: with nothing after it, a test is of $_, where a for, a map or a grep gives it.
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
mk("a.txt", "hello\n");
mk("b", "");
mkdir("d");
for ("a.txt", "nope", "d") {
    say "$_: ", (-e) ? "there" : "gone";
    say "dir" if -d;
}
my @there = grep { -e } ("a.txt", "x", "b", "d");
say "@there";
my @files = grep { -f } ("a.txt", "x", "b", "d");
say "@files";
my @sizes = map { -s } ("a.txt", "b");
say "@sizes";
my @big = grep { -s $_ } ("a.txt", "b");
say "@big";
say join(",", map { (-d) ? "d" : "f" } ("a.txt", "d"));
