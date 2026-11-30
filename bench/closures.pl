# bench: micro
# sizes: 200000 400000 800000
# Closures: counters made in a loop, each called a few times, and a
# compose of two anonymous subs called through references.
use v5.42;

sub counter ($start) {
    my $c = $start;
    return sub ($by) { $c += $by; return $c };
}
sub compose ($f, $g) {
    return sub ($x) { return $f->($g->($x)) };
}

my $n = 0 + (shift(@ARGV) // 1000);
my $sum = 0;
my $inc = sub ($x) { return $x + 1 };
my $dbl = sub ($x) { return ($x * 2) % 1000003 };
my $both = compose($inc, $dbl);
for my $i (1 .. $n) {
    my $c = counter($i);
    $c->(1);
    $c->(2);
    $sum = ($sum + $c->(3) + $both->($i)) % 1000003;
}
say $sum;
