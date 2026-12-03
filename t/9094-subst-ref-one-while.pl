# kind: refused
# perl is silent of it: the commify idiom (T938).
use v5.42;
my $n = 1234567;
1 while $n =~ s/^(\d+)(\d{3})/$1,$2/;
