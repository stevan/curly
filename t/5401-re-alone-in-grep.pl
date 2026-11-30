# perl: 'a' (D330).
use v5.42;
my @l = grep { /a/ } ("a", "b");
say "@l";
