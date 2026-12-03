use v5.42;
package Test;
use Util;
my $count = 0;
say "Test's statements run";
sub ok :export ($test, $name) {
    $count++;
    say $test ? "ok" : "not ok", " $count - $name";
    return $test;
}
