use v5.42;
# T278 in a replacement: perl takes the backslash away before a bracket of
# the replacement's own delimiters first, and interpolates after, so that
# $h\{k\} is $h{k}, an element. By a string's rules (11a) $h\{ is the
# scalar and a brace, and the line would print S{k}.
my %h = (k => "V");
my $h = "S";
my $s = "a";
$s =~ s{a}{$h\{k\}};
say $s;                              # V
my @x = ("E");
my $x = "S";
$s = "a";
$s =~ s[a][$x\[0\]];
say $s;                              # E
