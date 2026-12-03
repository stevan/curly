# kind: refused
# perl does not compile it: Can't modify constant item in substitution (s///).
use v5.42;
my $n = "abc" =~ s/a/b/;
