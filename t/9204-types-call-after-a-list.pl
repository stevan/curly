# An argument after a list reaches whichever parameter the list leaves it: nothing is held by its place (T952, D373).
use v5.42;
sub two(Str $s, Int $n) returns Str {
    return "$s $n";
}
sub pair() { return ("b", 2); }
my @none = ();
my @one = ("c");
say two(@none, "a", 1);
say two(@one, 3);
say two(pair());
