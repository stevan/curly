use v5.42;
package Other;
sub ok :export ($x) {
    return "Other::ok $x";
}
sub plain () {
    return 1;
}
