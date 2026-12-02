use v5.42;
package A;
my $x = "a";
my @list = (1, 2);
sub show() {
    return $x . scalar(@list);
}
sub set($v) {
    $x = $v;
    push @list, 3;
    return;
}
