use v5.42;
# The commify idiom. perl does not warn of the constant 1 (nor 0) in void
# context; the compiler refuses '1 while ...' today saying it does.
my $n = "1234567";
1 while $n =~ s/^(\d+)(\d{3})/$1,$2/;
say $n;
