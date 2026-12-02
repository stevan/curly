use v5.42;
package Must;
sub must :export ($x) {
    die "must be true" if !$x;
    return $x;
}
1;
