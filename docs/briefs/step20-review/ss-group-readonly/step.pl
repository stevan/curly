use v5.42;
my $s = "ab";
$s =~ s/(a)/$& . ($1 .= "x")/e;
say $s;
