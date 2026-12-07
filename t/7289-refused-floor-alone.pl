# kind: refused
# perl does not compile it: Not enough arguments for builtin::floor.
use v5.42;
for (1.5) {
    say floor;
}
