# kind: fault
# A call through a reference is tested as any is (T952).
use v5.42;
sub f(Int $n) returns Str {
    return "f got $n";
}
my $g = \&f;
say $g->(2);
say $g->("str");
