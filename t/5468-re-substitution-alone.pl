# Refused at step 19 as step 20's; taken at step 20c (D355, D360): /r of $_ in a map.
use v5.42;
for my $x ("a") {
    my @l = map { s/a/b/r } ($x);
    say "@l $x";
}
