# kind: fault
# The same, into a typed variable of the sub's own (T942).
use v5.42;
first();
my Int $n = 5;
say "after";
sub first() {
    my Int $m = $n;
    say $m;
}
