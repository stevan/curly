use v5.42;
# In a replacement, as in any string, '[' or '{' hard after $1 or $& is
# an element of perl's own @1, %1, @& or %&, undef here, with a warning.
# A build that takes $1 for the group and what follows for text prints
# [a[0]]b; the language has the same trap for $! (D273, T689).
my $s = "ab"; $s =~ s/(a)/[$1[0]]/; say $s;
$s = "ab"; $s =~ s/(a)/[$1{k}]/; say $s;
$s = "ab"; $s =~ s/(a)/[$&[0]]/; say $s;
$s = "ab"; $s =~ s/(a)/[$&{k}]/; say $s;
