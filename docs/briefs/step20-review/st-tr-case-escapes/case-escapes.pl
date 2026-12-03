use v5.42;
# In a tr list perl does not know \U \L \u \l \Q \E: it warns and takes the
# letter. A double-quoted string has them (D256).
my $s = "aA";
$s =~ tr/\Ua/X/;
say $s;                 # perl: XA, and "Unrecognized escape \U passed through"
