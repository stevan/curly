# kind: refused
# perl prints ne1 (T735).
use v5.42;
my $v = 'old';
sub ch() {
    $v = 'new';
    return 1;
}
sub two($p, $q) {
    return "$p$q";
}
my $f = \&two;
say $f->(substr($v, 0, 2), ch());
