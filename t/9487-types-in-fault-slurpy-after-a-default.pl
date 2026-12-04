# kind: fault
# A typed slurpy parameter's fault names the call's line, a default before it having run (D380).
use v5.42;
sub f($x //= 5,
      Int @rest) {
    return scalar(@rest);
}
my $s = "s";
say f(1, 2);
say f(undef, $s);
