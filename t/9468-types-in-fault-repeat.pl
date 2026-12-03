# kind: fault
# A list repeated (D374).
use v5.42;
my @one = ("a");
my Str @s = (@one) x 2;
say "@s";
my Int @bad = (@one) x 2;
say "after";
