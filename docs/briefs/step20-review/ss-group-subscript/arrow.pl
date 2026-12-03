use v5.42;
# '->[' hard after $1: a dereference of the group's string, which dies
# under strict refs. (A fault would do; text would be WRONG.)
my $s = "ab"; $s =~ s/(a)/[$1->[0]]/; say $s;
