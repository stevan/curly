# inc: t/6724-mod-handles-let-go.lib
# file: in.txt=one\ntwo\n
# T872: a module's variables that no sub names end with its statements, and a handle one held is closed: what it wrote is there to read.
use v5.42;
use Setup;
open(my $fh, "<", "made.txt");
my $l = <$fh>;
close($fh);
print $l;
say Setup::kept();
