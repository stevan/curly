use v5.42;
# s///r that finds nothing gives a copy of the value, a number still, and
# not the string the number makes: "Under /r the new string, made whether
# or not anything matched". (Seen first by the reader of split and tr,
# st-aside-subst-r.) The string "0.333333333333333" times 3 is
# 0.999999999999999, and "0.3" is == 0.3.
my $z = 1/3;
my $r = $z =~ s/z/y/r;
say $r * 3;                          # 1
my $p = 0.1 + 0.2;
my $q = $p =~ s/z/y/r;
say $q == 0.3 ? "same" : "not";      # not
my $m = $p =~ s/0/0/r;
say $m == 0.3 ? "same" : "not";      # same: a match makes the string
