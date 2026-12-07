# kind: fault
# env: CURLY_GC_STRESS=0
# D413, D276: and the one an open asks for.
use v5.42;
sub save($text) {
    open(my $out, ">", "saved.txt") or die "no\n";
    print $out $text;
    return 1;
}
save("kept\n");
open(my $back, "<", "saved.txt") or die "no\n";
print <$back>;
