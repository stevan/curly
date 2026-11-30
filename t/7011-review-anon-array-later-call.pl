# kind: refused
# perl prints x!: the items of [ ] are copied when the array is made, after the call (T733).
use v5.42;
my $x = 'x';
sub bump() {
    $x .= '!';
    return 'b';
}
my $r = [$x, bump()];
say $r->[0];
