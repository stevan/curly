# T900: the place keeps its old value until the end, and is stored once, only when something was replaced; a die leaves it as it was.
use v5.42;
my $s = "aaa";
$s =~ s/a/$s/g;
say $s;
my $t = "aXa";
sub peek () {
    return $t;
}
$t =~ s/X/peek()/e;
say $t;
my $u = "aaa";
my $n = 0;
sub boom ($x) {
    $n++;
    die "boom\n" if $n == 2;
    return "X";
}
try {
    $u =~ s/a/boom($&)/ge;
}
catch ($e) {
    print "caught $e";
}
say $u;
my @a = ("x");
for my $v (@a) {
    $a[0] =~ s/z/y/;
    say $v;
}
my $z = 1 / 3;
$z =~ s/q/r/;
say $z * 3;
