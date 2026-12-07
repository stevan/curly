use v5.42;
# the same with step 21b's own words (no 21c): D276's "nothing a program reads can tell"
sub w {
    open(my $fh, '>', "cyc2.txt") or die "open\n";
    my $h = { fh => $fh };
    $h->{self} = $h;
    print {$fh} "hello";
    return;
}
w();
open(my $in, '<', "cyc2.txt") or die "open\n";
my $l = <$in>;
say defined $l ? "read [$l]" : "read nothing";
