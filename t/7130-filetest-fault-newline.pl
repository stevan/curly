# kind: fault
# D401, T987: a test that cannot ask, of a name that ends in a newline; perl warns, Unsuccessful stat on filename containing newline.
use v5.42;
open(my $f, ">", "a\n") or die "no\n";
close($f);
say -e "a\n" ? "there" : "gone";
say -e "b\n" ? "there" : "gone";
