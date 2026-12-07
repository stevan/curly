use v5.42;
# The predicate idiom, called where a list is wanted: a failed match gives
# nothing there, so the list is shorter.
sub has_x($s) returns Bool { return $s =~ /x/ }
my @flags = map { has_x($_) } ("x", "y", "x");
say scalar(@flags);
