use v5.42;
# A '#' hard after the pattern's closing bracket is the replacement's
# delimiter to perl, not a comment: the replacement here is X. A build
# that skips a comment between the two parts takes { say "hi" } for it.
my $x = "abc";
$x =~ s{a}#X#;
{ say "hi" }
say $x;
