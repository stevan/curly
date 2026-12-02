use v5.42;
package Util;
say "loading Util";
my $count = 0;
sub twice($x) {
    $count++;
    return $x * 2;
}
sub count() {
    return $count;
}
