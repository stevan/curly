# kind: fault
# D413: the file is the file, by any name: renamed, and opened by the new one.
use v5.42;
sub drop() {
    open(my $g, ">", "d") or die "no\n";
    print $g "dropped\n";
    return 1;
}
drop();
say rename("d", "e");
open(my $h, "<", "e") or die "no\n";
