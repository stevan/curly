# kind: fault
# A parameter is tested in the sub, and the fault names the call's line (T952).
use v5.42;
sub f(Int $n) returns Str {
    return "f got $n";
}
my $v = "str";
say f(1);
say f($v);
say "after";
