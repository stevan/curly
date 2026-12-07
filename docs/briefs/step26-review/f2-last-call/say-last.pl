use v5.42;
# The last statement is `say`: an expression to perl, a `call` statement to
# the tree, which the type pass does not read as a way out; the generator
# gives back true.
sub f() returns Int { say "hi" }
my $x = f();
say "got $x";
