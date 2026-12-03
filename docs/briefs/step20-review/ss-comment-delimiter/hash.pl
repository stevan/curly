use v5.42;
# A '#' hard after the pattern's closing bracket is the replacement's
# delimiter to perl, not a comment: the replacement here is X, and the
# next line a block and an empty statement. A build that skips a comment
# between the two parts takes { say "hi" } for the replacement, and the
# line is a whole statement either way.
my $x = "abc";
$x =~ s{a}#X#;
{ say "hi" };
say $x;
