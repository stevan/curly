# D356: the string is made a string as =~ makes one: a number, an expression; what a split gives are new strings.
use v5.42;
say join("|", split /\./, 3.14);
say join("|", split /3/, 12345);
say join("|", split /,/, join(",", "a", "b"));
my $s = "a,b";
my @p = split /,/, $s;
$p[0] = "z";
say "$s @p";
$s = "c";
say "@p";
my @c = sort { $a cmp $b } split //, "bca";
say "@c";
say join("", reverse split //, "abc");
for my $f (split /,/, "a,b,,") {
    print "[$f]";
}
print "\n";
my @a = split /,/, "a,b";
push @a, split /;/, "c;d";
say "@a";
say scalar(@a);
