use v5.42;
package Bad;
say "Bad";
my @a = (1, 2);
my $r = \@a;
say $r + 1;
