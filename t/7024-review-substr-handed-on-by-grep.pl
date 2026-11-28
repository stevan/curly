# kind: refused
# perl prints ne 1: grep hands the piece on (T735).
use v5.42;
my $v = 'old';
sub ch() {
    $v = 'new';
    return 1;
}
sub two($p, $q) {
    return "$p$q";
}
my @l = ((grep { 1 } substr($v, 0, 2)), ch());
say "@l";
