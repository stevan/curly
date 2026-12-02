use v5.42;
package Util;
my $calls = 0;
say "Util's statements run";
sub twice ($x) {
    $calls++;
    return $x * 2;
}
sub calls () { return $calls }
