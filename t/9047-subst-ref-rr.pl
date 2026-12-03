# kind: refused
# perl takes /rr for /r.
use v5.42;
my $s = "ab";
my $t = $s =~ s/a/b/rr;
