# kind: fault
# A read returned from a sub with returns (D376).
use v5.42;
my Int @a = (1);
sub at(Int $i) returns Int {
    return $a[$i];
}
say at(0);
say at(3);
