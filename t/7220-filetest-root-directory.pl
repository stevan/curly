# D401: who runs it may run a directory, or may not: root does, of any mode; the owner of one with no x does not. The same line whoever runs the test.
use v5.42;
sub mk($n, $text) {
    open(my $f, ">", $n) or die "no $n\n";
    print $f $text;
    close($f);
    return 1;
}
mk("f", "x");
mkdir("d", 0o600);
mkdir("e", 0o700);
my $root = -w "/" ? 1 : 0;
my $runs = -x "d" ? 1 : 0;
say $runs == $root ? "as perl" : "differs";
say -x "e" ? "runs" : "no";
say -x "f" ? "runs" : "no";
