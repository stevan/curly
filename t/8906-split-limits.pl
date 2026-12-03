# D357: a limit above 0 is at most that many fields, the trailing ones kept; below 0 no bound; 0 none; captures do not count.
use v5.42;
sub show (@l) {
    return join("|", map { defined($_) ? "[$_]" : "u" } @l);
}
say show(split /,/, "a,b,c", 0);
say show(split /,/, "a,b,c", 1);
say show(split /,/, "a,b,c", 2);
say show(split /,/, "a,b,c", 99);
say show(split /,/, "a,b,c,,", 4);
say show(split /,/, "a,b,c", -2);
say show(split /(,)/, "a,b,c", 2);
say show(split /,/, "a,b,c", 0x2);
my $l = 2;
say show(split /,/, "a,b,c", $l);
say show(split /,/, "a,b,c", -$l);
