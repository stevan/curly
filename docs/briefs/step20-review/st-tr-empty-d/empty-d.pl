use v5.42;
# Under /d an empty replacement is not the search list again: it deletes.
# perl warns "Useless use of /d" only when the written replacement is not
# empty and exactly as long as the search list (op.c: rlen != 0 && r_count
# == t_count).
my $s = "abcabc";
my $n = ($s =~ tr/a//d);
say "$n $s";            # perl: 2 bcbc
my $t = "abc";
$t =~ tr/abc//d;
say "[$t]";             # perl: [], no warning
my $u = "abc";
$u =~ tr///d;
say "[$u]";             # perl: [abc], no warning
