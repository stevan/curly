use v5.42;
package Check;
use Test qw(ok is);
sub check :export ($n) {
    ok($n > 0, "positive");
    return is(helper($n), $n * 2, "doubled");
}
sub helper ($n) {
    return $n * 2;
}
1;
