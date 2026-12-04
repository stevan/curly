# $v //= E narrows for the rest of the block when E is of the type (D395).
use v5.42;
sub port(Maybe[Int] $p, Maybe[Str] $host) returns Str {
    $p //= 80;
    $host //= "localhost";
    my Int $n = $p;
    my Str $h = $host;
    return "$h:$n";
}
sub known() returns Int { return 7; }
sub seven(Maybe[Int] $x) returns Int {
    $x //= known();
    return $x;
}
sub loud(Maybe[Int] $x) returns Int {
    $x //= die "nothing\n";
    return $x;
}
say port(undef, undef), " ", port(8080, "h"), " ", seven(undef), seven(1), " ", loud(2);
