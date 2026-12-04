# kind: fault
# s/// gives the count, or false when nothing matched (T955).
use v5.42;
my $s = "a,b";
my Int $c = ($s =~ s/,/;/g);
say $c;
my Int $d = ($s =~ s/x/y/);
say "after";
