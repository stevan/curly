# step 20a, mended by 20c: after a tr, and after an s/// with its /e code, a slash is a division, as it is after any value.
use v5.42;
my $s = "aaaa";
my $n = $s =~ tr/a// / 2;
say $n;
my $t = "abab";
say $t =~ s/a/x/gr =~ tr/x// / 1;
my $e = "a";
say $e =~ s/a/4/er / 2;
