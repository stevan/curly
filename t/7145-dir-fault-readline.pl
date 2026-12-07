# kind: fault
# D404, D277: a line read from a directory's handle; perl warns, readline() on unopened filehandle, and gives undef.
use v5.42;
opendir(my $d, ".") or die "no dir\n";
my $l = <$d>;
say defined($l) ? "line" : "undef";
