# D355: a tr changes a variable in a loop, in a while test, as a part of a for.
use v5.42;
my $s = "aaa";
my $steps = 0;
while ($s =~ tr/a/b/) {
    $steps++;
}
say "$steps $s";
my $t = "abc";
for (my $i = 0; $i < 2; $t =~ tr/a-c/b-d/) {
    $i++;
}
say $t;
my @w = ("ab", "cd");
my @u;
for my $w (@w) {
    (my $c = $w) =~ tr/a-z/A-Z/;
    push @u, $c;
}
say "@u";
