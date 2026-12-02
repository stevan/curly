use v5.42;
package Fn;
my $n = 10;
my @made = map { my $k = $_; sub { $n = $n + $k; return $n; } } 1 .. 2;
sub makers() {
    return @made;
}
sub twice($x) {
    return $x * 2;
}
sub ref_of() {
    return \&twice;
}
sub sorted(@l) {
    return sort { $a <=> $b } @l;
}
