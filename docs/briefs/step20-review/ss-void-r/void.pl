use v5.42;
# s///r whose value nothing takes: perl warns, as it does of any value
# thrown away. The rules give /r a value and say nothing of a statement
# that is one; the checker's "only has a value" refusal must see an s///r
# as a value, where an s/// without /r is a change.
my $s = "abc";
$s =~ s/a/X/r;
$s =~ s/b/Y/r if length $s;
for my $x ("p", "q") { $x =~ s/p/P/r }
say $s;
