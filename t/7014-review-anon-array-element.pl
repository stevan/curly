# kind: refused
# perl prints 5 (T733).
use v5.42;
my @a = (1);
sub bump() {
    $a[0] = 5;
    return 'b';
}
my $r = [@a, bump()];
say $r->[0];
