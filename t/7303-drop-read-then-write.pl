# kind: fault
# T700: a handle for reading dropped is nothing (the first turn reads); one for writing is.
use v5.42;
open(my $w0, ">", "f.txt") or die "no\n";
print $w0 "0\n";
close($w0) or die "no\n";
for my $i (1 .. 3) {
    {
        open(my $r, "<", "f.txt") or die "no\n";
        my $l = <$r>;
        chomp $l;
        say "read $l";
        say eof($r) ? "end" : "more";
    }
    open(my $w, ">", "f.txt") or die "no\n";
    print $w "$i\n";
}
