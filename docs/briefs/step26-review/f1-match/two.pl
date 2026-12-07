use v5.42;
# A match is a Bool to the type pass, so Q2's rule proves this returns test;
# where a list is wanted the match gives its two captures.
sub split_ab($s) returns Bool { return $s =~ /(a)(b)/ }
my @r = split_ab("ab");
say scalar(@r), ": @r";
