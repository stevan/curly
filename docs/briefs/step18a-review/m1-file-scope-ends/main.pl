use v5.42;
use Setup;
warn "main warns";
open(my $fh, '<', 'made.txt');
my $line = <$fh>;
close($fh);
print defined($line) ? $line : "made.txt is empty\n";
