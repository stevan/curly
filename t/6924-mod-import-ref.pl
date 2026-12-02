# inc: t/6924-mod-import-ref.lib
# D350: a reference to an import, called and passed.
use v5.42;
use Test qw(ok is);
my $f = \&ok;
$f->(1, "through a reference");
sub each_of ($check, @xs) {
    for my $x (@xs) {
        $check->($x, $x, "is $x");
    }
    return;
}
each_of(\&is, 1, 2);
my @r = map { ok($_, "in a map: $_") } 1, 0;
say scalar(@r);
