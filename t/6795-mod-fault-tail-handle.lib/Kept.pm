use v5.42;
package Kept;
open(my $fh, "<", "in.txt");
my $l = <$fh>;
sub fh() {
    return $fh;
}
say "read";
die "bad\n";
