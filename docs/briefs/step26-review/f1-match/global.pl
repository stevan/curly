use v5.42;
# /g where a list is wanted gives what it matched, a Str, from a sub that
# returns Bool: the value's type, not only the count, is the context's.
sub any_a($s) returns Bool { return $s =~ /a/g }
my @r = any_a("banana");
say "@r";
