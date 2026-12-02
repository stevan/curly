use v5.42;
package Counter;
my $made = 0;
sub counter :export ($from) {
    $made++;
    my $n = $from;
    return sub () {
        $n++;
        return $n;
    };
}
sub total :export () {
    return $made;
}
1;
