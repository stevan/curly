use v5.42;
# perl takes the backslash away before a delimiter in the replacement's
# text before it reads the code of an /e. In single quotes, and in q(),
# a backslash before '/' or '}' would otherwise stay.
my $s = "axb";
$s =~ s/x/'\/'/e;
say $s;                              # a/b
$s = "axb";
$s =~ s/x/q(\/)/e;
say $s;                              # a/b
$s = "axb";
$s =~ s{x}{'\}'}e;
say $s;                              # a}b
$s = "axb";
$s =~ s{x}{'\{'}e;
say $s;                              # a{b
$s = "axb";
$s =~ s/x/'a\\b'/e;
say $s;                              # aa\bb: a backslash before anything else stays
