use v5.42;
package Ev;
sub odd ($n) {
    return $n == 0 ? 0 : even($n - 1);
}
sub even :export ($n) {
    return $n == 0 ? 1 : odd($n - 1);
}
1;
