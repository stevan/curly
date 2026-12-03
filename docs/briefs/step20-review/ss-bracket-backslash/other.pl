use v5.42;
# A backslash before a bracket that is not the replacement's own stays an
# escape, as in any string.
my %h = (k => "V");
my $h = "S";
my $s = "a";
$s =~ s(a)($h\{k\});
say $s;                              # S{k}
$s = "a";
$s =~ s{a}{$h\[0]};
say $s;                              # S[0]
