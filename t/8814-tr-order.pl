# T905, D355: a change in an earlier part, read in a later one, agrees; a string made where it stands is made before.
use v5.42;
my $s = "a";
my $n = ($s =~ tr/a/b/) . $s;
say $n;
$s = "a";
my $m = "$s" . ($s =~ tr/a/c/);
say $m;
my @a = ("ab");
for my $i (0 .. $#a) {
    $a[$i] =~ tr/a/z/;
}
say "@a";
