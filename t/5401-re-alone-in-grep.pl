# perl: 'a' (D328).
use v5.42;
my @l = grep { /a/ } ("a", "b");
say "@l";
