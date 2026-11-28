# kind: refused
# perl prints ne1: the loop walks the piece of the string itself (T735).
use v5.42;
my $v = 'old';
sub ch() {
    $v = 'new';
    return 1;
}
sub two($p, $q) {
    return "$p$q";
}
for my $x (substr($v, 0, 2), ch()) {
    print $x;
}
say '';
