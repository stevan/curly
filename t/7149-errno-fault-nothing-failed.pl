# kind: fault
# D405, D273: $! where no call has failed; perl gives whatever was left there.
use v5.42;
mkdir("d") or die "no\n";
say "made";
my $why = "$!";
say $why;
