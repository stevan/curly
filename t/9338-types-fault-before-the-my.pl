# kind: fault
# A named sub called before a file's my has run reads undef (T942).
use v5.42;
my $first = peek();
my Int $n = 5;
sub peek() returns Int {
    return $n;
}
say "after";
