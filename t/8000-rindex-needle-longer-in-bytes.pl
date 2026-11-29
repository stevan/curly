# D322: the needle's bytes do not fit before the end of the subject.
use v5.42;
use utf8;
use open ':std', ':encoding(UTF-8)';
my $s = "aaa" . "a";
say rindex($s, "😀");
