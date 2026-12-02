use v5.42;
package Test;
my $n = 0;
sub ok :export ($t, $name) {
    $n++;
    say $t ? "ok" : "not ok", " $n - $name";
    return $t;
}
sub is :export ($g, $w, $name) {
    return ok($g eq $w, $name);
}
sub hidden ($x) {
    return "hidden $x";
}
1;
