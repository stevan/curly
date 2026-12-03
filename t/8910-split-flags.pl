# D226: the flags i, m, s and x on split's pattern.
use v5.42;
sub show (@l) {
    return join("|", @l);
}
say show(split /A/i, "xaYAz");
say show(split / , /x, "a,b");
say show(split /$/m, "a\nb\n");
say show(split /$/, "a\nb\n");
say show(split /a.b/s, "1a\nb2");
say show(split /\d/, "a1b22c");
