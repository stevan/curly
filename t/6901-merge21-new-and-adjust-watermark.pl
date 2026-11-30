# By hand, with perl's answers (the merge of step 21 into main, T700 with 17a): an ADJUST block and a
# field's default that open a file, run by `new` in a loop that wrote the file a statement before.
use v5.42;
use experimental 'class';
sub put($s) { open(my $fh, '>>', 'log.txt') or die "no\n"; print $fh "$s\n"; return length($s); }
class Entry {
    field $text :param;
    field $len = main::put("default $text");
    ADJUST { open(my $fh, '>>', 'log.txt') or die "no\n"; print $fh "adjust $text\n"; }
    method len { $len }
}
my $total = 0;
for my $w ('a', 'bb', 'ccc') {
    { open(my $fh, '>>', 'log.txt') or die "no\n"; print $fh "block $w\n"; }
    $total += Entry->new(text => $w)->len;
}
say $total;
open(my $r, '<', 'log.txt') or die "no\n";
print <$r>;
