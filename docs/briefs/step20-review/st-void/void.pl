use v5.42;
my $s = "a,b";
$s =~ tr/a/b/r;         # perl: Useless use of non-destructive transliteration (tr///r) in void context
split /,/, $s;          # perl: Useless use of split in void context
say "ok";
