# kind: refused
# perl raises the s/// of $_, which binds tighter (T918).
use v5.42;
my $s = "ab";
say $s =~ s/a/b/ ** 2;
