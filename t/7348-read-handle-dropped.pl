# D413 Q2: a handle for reading that was dropped bars nothing: its file is written, and read again.
use v5.42;
open(my $o, ">", "f") or die "no\n";
print $o "one\n";
close($o);
sub first($n) {
    open(my $in, "<", $n) or die "no\n";
    my $l = <$in>;
    return $l;
}
print first("f");
open($o, ">>", "f") or die "no\n";
print $o "two\n";
close($o);
print first("f");
say -s "f";
