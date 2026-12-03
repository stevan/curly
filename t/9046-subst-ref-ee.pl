# kind: refused
# perl works the replacement out and runs what it gives as code (D20).
use v5.42;
my $s = "ab";
my $c = '"x"';
$s =~ s/a/$c/ee;
