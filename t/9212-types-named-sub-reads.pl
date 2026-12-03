# A named sub reads a typed variable of the file: tested there, since the sub may be called before the my has run (T942).
use v5.42;
my Int $limit = 5;
my Str $unit = "kg";
sub over(Int $n) returns Bool {
    return $n > $limit;
}
sub shown(Int $n) returns Str {
    my Str $u = $unit;
    return "$n $u";
}
sub raise() {
    $limit += 1;
}
say over(5) ? "over" : "under";
raise();
say over(6) ? "over" : "under";
say shown(7);
say $limit;
