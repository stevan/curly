# D322: $#a = -1 empties the array; the store check must not fault on it.
use v5.42;
my @a = (1, 2, 3);
$#a = -1;
say scalar(@a);
