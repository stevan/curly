# T893, T924: a string of one space, however written, is awk's way; the pattern of one space is not; blanks before the limit counts; perl's blanks past ASCII.
use v5.42;
use utf8;
use open ":std", ":encoding(UTF-8)";
sub show (@l) {
    return join("|", map { defined($_) ? "[$_]" : "u" } @l);
}
say show(split ' ', "  a b  c ");
say show(split " ", "  a b  c ");
say show(split "\x20", " a b");
say show(split q( ), " a b");
say show(split / /, " a b");
say show(split m{ }, " a b");
say show(split ' ', "a b ", -1);
say show(split ' ', "a b c", 2);
say show(split ' ', "  a b ", 1);
say show(split ' ', "   ", -1);
say show(split ' ', "a\x{a0}b\x{2028}c\x{85}d\te\nf");
say show(split /\s+/, "  a b");
