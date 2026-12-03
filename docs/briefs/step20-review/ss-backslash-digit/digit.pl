use v5.42;
# In a replacement \1 to \9, with no digit after, are $1 to $9, with a
# warning; in any other string \2 is the character 2. The rules refuse \1
# and read the rest by a string's rules.
my $s = "ab"; $s =~ s/(a)(b)/[\2\1]/; say $s;     # [ba], two warnings
