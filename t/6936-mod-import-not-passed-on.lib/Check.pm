use v5.42;
package Check;
use Test qw(ok);
sub check :export ($n) {
    return ok($n, "checked");
}
1;
