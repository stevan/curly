use v5.42;
open(my $o, ">", "f") or die "no\n";
print $o "one\ntwo\n";
close($o);
sub r() {
    open(my $in, "<", "f") or die "no\n";
    my $h = { in => $in };
    $h->{self} = $h;
    my $l = <$in>;
    return 1;
}
r();
my @big = map { [$_] } (1 .. 2000);
die "stopped";
