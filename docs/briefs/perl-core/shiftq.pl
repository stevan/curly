use v5.42;
my $n = 0 + (shift(@ARGV) // 1000);
my @q = (1 .. $n);
my $s = 0;
while (@q) { $s += shift @q; }
say $s;
