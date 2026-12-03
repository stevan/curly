use v5.42;
# GAP: when is the stamp put on? The array is there before its `my` runs
# (T942's fact, for a container), and `my @a;` does not empty it.
f();
my     @a;
say "after my: @a";
for my     $n (@a) { say "an Int: $n" }
sub f { push @a, "x"; }
