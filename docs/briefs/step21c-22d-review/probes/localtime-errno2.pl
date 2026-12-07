use v5.42;
# the last failing call is the open (EISDIR, 21), so D405 lets "$!" be read
mkdir("d");
my $ok = open(my $fh, '>', "d");
my $when = localtime(0);
say "open failed: $!" unless $ok;
