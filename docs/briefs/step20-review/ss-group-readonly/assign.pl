use v5.42;
# $1 and $& are read-only to perl: a change of one in an /e replacement
# dies. The rules refuse a change of the place, not of $1, which is no
# variable of the program; a build that holds the group in a temporary
# the code can assign prints xb.
my $s = "ab";
$s =~ s/(a)/$1 = "x"/e;
say $s;
