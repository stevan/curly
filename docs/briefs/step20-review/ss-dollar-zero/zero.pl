use v5.42;
# $0 and ${0} in a replacement are the program's name, not group 0 (the
# whole match, to the matcher). The rules list $1 to $9 and refuse a
# group past the pattern's; 0 is not past them.
my $s = "ab"; $s =~ s/(a)/[$0]/; say $s;
$s = "ab"; $s =~ s/(a)/[${0}]/; say $s;
