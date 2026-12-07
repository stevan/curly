use v5.42;
say floor(1e15);
say floor(1000000000000000);
say ceil(4503599627370495.5);
say floor(9007199254740991);
say "n=" . floor(2e15);
my $f = floor(1e15); say $f; my $g = $f + 1; say $f;   # prints two ways, as any whole float of this size does
say floor(999999999999999.5);                          # below 1e15: the same either way
