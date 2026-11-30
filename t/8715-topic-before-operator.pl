# kind: refused
# D328.
use v5.42;
for (qw(a)) {
    say length == 1 ? "y" : "n";
}
