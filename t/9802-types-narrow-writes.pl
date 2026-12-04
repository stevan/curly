# A narrowing holds up to the first statement that writes the variable, whose own right side is still read narrowed (D394, T972).
use v5.42;
sub steps(Maybe[Int] $m) returns Int {
    my Int $t = 0;
    while (defined $m) {
        $t += $m;
        $m = $m < 3 ? $m + 1 : undef;
    }
    return $t;
}
sub halves(Maybe[Int] $m) returns Str {
    my Str $out = "";
    if (defined $m) {
        my Int $was = $m;
        $m += 10;
        $out = "$was " . ($m // "undef");
    } else {
        $m = 0;
    }
    return $out . " " . ($m // "undef");
}
say steps(1), " ", steps(undef), " ", halves(5), " / ", halves(undef);
my Maybe[Int] $outer = 4;
if (defined $outer) {
    my Int $kept = $outer;
    for my $i (1, 2) { $outer = undef; }
    say $kept, " ", defined($outer) ? "still" : "gone";
}
