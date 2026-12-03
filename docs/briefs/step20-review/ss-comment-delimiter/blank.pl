use v5.42;
# After a blank, '#' is a comment, and the replacement is on the next line.
my $x = "abc";
$x =~ s{a} # c
{b};
say $x;
