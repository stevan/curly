use v5.42;
# Outside this review's scope (s///, another reviewer's), seen in passing.
# s/// that finds nothing leaves a Num as it was (unlike tr, F2), and s///r
# that finds nothing gives a copy of the value itself, not a string: the
# proposal says "Under /r the new string, made whether or not anything
# matched".
my $x = 1/3;
$x =~ s/z/y/;
say $x * 3;             # perl: 1
my $z = 1/3;
my $r = $z =~ s/z/y/r;
say $r * 3;             # perl: 1   (a string "0.333333333333333" would give 0.999999999999999)
my $q = $z =~ s/3/4/r;
say $q * 3;             # perl: 1.3   (the string "0.433333333333333")
