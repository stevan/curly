use v5.42;
# A '-' hard after a range, not last, is a death at compile time.
my $s = "-d";
$s =~ tr/a-c-e/X/;      # perl: Ambiguous range in transliteration operator
say $s;
