# T901, D227: / or two parts in brackets, blanks and a new line between.
use v5.42;
my $s = "x";
$s =~ s{x} {y};
say $s;
$s =~ s{y}
  {z};
say $s;
$s =~ s(z)[a];
say $s;
$s =~ s<a><bb>g;
say $s;
$s =~ s[b]{c};
say $s;
