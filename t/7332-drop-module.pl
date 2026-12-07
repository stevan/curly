# inc: t/6724-mod-handles-let-go.lib
# file: in.txt=one\ntwo\n
# kind: fault
# T872: a module's my that no sub names ends with its statements; the handle it held was not closed.
use v5.42;
use Setup;
open(my $fh, "<", "made.txt") or die "no\n";
my $l = <$fh>;
print $l;
