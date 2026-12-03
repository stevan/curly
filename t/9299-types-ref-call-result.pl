# kind: refused
# A call has the type its sub returns.
use v5.42;
sub f() returns Str {
    return "s";
}
my Int $n = f();
