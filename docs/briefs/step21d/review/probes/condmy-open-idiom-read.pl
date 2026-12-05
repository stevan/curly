use v5.42;
if (open(my $fh, ">", "f")) {
    print $fh "hello\n";
}
open(my $in, "<", "f") or die "no\n";
my $l = <$in>;
say defined($l) ? "read [$l]" : "read nothing";
