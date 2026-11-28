# kind: refused
# perl prints x! (T733).
use v5.42;
my $x = 'x';
sub bump() {
    $x .= '!';
    return 'b';
}
my $r = { p => $x, q => bump() };
say $r->{p};
