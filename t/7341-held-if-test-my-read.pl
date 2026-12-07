# kind: fault
# T998: and read. perl: nothing.
use v5.42;
if (open(my $fh, ">", "f")) {
    print $fh "hello";
}
open(my $in, "<", "f") or die "no\n";
my $l = <$in>;
say defined($l) ? "read [$l]" : "read nothing";
