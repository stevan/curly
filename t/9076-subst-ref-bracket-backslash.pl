# kind: refused
# perl takes the backslash away first, and reads $h{k} (T929).
use v5.42;
my %h = (k => "V");
my $h = "S";
my $s = "a";
$s =~ s{a}{$h\{k\}};
