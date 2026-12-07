use v5.42;
# run as: perl buf-stdout.pl > out; cat out | tail -c 20
print "x" x 5000, "\n";
my $n = -s "/dev/stdout";
say "size ", $n;
say "empty" if -z "out";
