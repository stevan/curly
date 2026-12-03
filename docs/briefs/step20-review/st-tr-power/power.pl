use v5.42;
# `**` binds tighter than `=~` (T561, step 19's refusal for a pattern): the
# right side is `tr/a// ** 2`, a count of $_ raised, matched as a pattern.
for ("aa") {
    my $s = "x4";
    say $s =~ tr/a// ** 2 ? "y" : "n";      # perl: y   (read as ($s =~ tr/a//) ** 2 it is n)
}
