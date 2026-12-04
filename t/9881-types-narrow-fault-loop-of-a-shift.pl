# kind: fault
# Only a read of a line is the loop of D396: a shift is stored and tested as any read of an element is (D376).
use v5.42;
my Int @q = (1, 2);
while (my Int $x = shift @q) {
    say $x;
}
say "after";
