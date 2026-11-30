# kind: refused
# D330.
use v5.42;
for (qw(a)) {
    say length == 1 ? "y" : "n";
}
