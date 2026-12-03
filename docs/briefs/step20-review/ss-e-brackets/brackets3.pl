use v5.42;
# And in a comment: the '}' in it ends the replacement, and what is left
# of the line is the flags and the rest of the statement.
my $s = "axb";
$s =~ s{x}{1 # }
}e;
say $s;
