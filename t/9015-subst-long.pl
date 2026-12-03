# env: CURLY_GC_STRESS=0 CURLY_GC_POISON=0 CURLY_HEAP_CAP=16777216
# D326, D244: a substitution of many matches over a long string, the new string growing as .= grows one; one operation for the step limit; its memory under a cap of 16 MB, the collector run as it would be (a collection at every allocation would take minutes here).
use v5.42;
my $s = "a" x 100000;
my $n = $s =~ s/a/bb/g;
say length($s), " $n";
my $t = "ab" x 50000;
$t =~ s/(a)(b)/$2$1/g;
say substr($t, 0, 6), " ", length($t);
my $u = "x" x 70000;
$u =~ s/x/$&/g;
say length($u);
my $v = join(",", 1 .. 20000);
my $c = $v =~ s/(\d+)/$1 * 2/ge;
say $c, " ", substr($v, -11);
