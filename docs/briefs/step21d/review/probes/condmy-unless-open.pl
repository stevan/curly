use v5.42;
unless (open(my $fh, ">", "f")) { die "no\n"; }
my $n = -s "f";
say "size $n";
