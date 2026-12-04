# kind: fault
# Nor is defined of a shift a read of a line: the store that ends the loop is tested (D396, D376).
use v5.42;
my Int @q = (0, 2);
while (defined(my Int $x = shift @q)) {
    say $x;
}
say "after";
