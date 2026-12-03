# kind: refused
# A named sub's store in a file's typed array is held like any other (T959).
use v5.42;
f();
my Int @a;
sub f {
    push @a, "x";
}
