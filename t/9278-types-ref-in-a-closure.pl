# kind: refused
# A closure's write is in the source, where the checker reads it (D370).
use v5.42;
my Int $n = 1;
my $f = sub { $n = "two"; };
