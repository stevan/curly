# kind: fault
# A named sub's store before the my has run is held: the stamp is on as the block is made (T959).
use v5.42;
f("x");
my Int @a;
say "after";
sub f($v) {
    push @a, $v;
}
