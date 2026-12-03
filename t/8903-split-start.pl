# T892, T915: a pattern that is ^ and nothing more, however written, is ^ under /m; nothing else is.
use v5.42;
sub show (@l) {
    return join("|", map { defined($_) ? "[$_]" : "u" } @l);
}
say show(split /^/, "a\nb\nc");
say show(split /(?:^)/, "a\nb\nc");
say show(split m{ ^ }x, "a\nb");
say show(split /^/, "a\n\nb\n");
say show(split /^a/, "a\na\nb");
say show(split /^|,/, "a\nb,c");
say show(split /(^)/, "a\nb");
say show(split /^/, "\nab\n", 2);
