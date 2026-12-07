# kind: fault
# T700 with 17a: a field's default, run by new, that opens the file a block wrote a statement before.
use v5.42;
use experimental 'class';
sub put($s) {
    open(my $fh, ">>", "log.txt") or die "no\n";
    print $fh "$s\n";
    return length($s);
}
class Entry {
    field $text :param;
    field $len = main::put("default $text");
    method len { $len }
}
my $total = 0;
for my $w ("a", "bb", "ccc") {
    {
        open(my $g, ">>", "log.txt") or die "no\n";
        print $g "block $w\n";
    }
    $total += Entry->new(text => $w)->len;
}
