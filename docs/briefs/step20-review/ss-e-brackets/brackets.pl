use v5.42;
# perl finds the end of a bracketed replacement by counting brackets in
# the text, quotes and comments unseen, and only then reads the code: a
# '}' in a string ends the replacement. perl does not compile this.
my $s = "axb";
$s =~ s{x}{ "}" }e;
say $s;
