use v5.42;
# \10, \12 and \0 are octal there as in a string, in silence: the
# character 8, a newline, NUL.
my $s = "ab"; $s =~ s/(a)/[\10|\12|\0]/; say join ".", map { ord } split //, $s;
