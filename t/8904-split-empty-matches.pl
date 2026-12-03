# T894: a match of no length is never where a field begins, and the matcher looks for a longer one there.
use v5.42;
sub show (@l) {
    return join("|", map { defined($_) ? "[$_]" : "u" } @l);
}
say show(split /|a/, "xaby");
say show(split /a|/, "xaby");
say show(split /x*/, "axxb");
say show(split /x*/, "abc");
say show(split /(b*)/, "abbbc");
say show(split /b*/, "abbbc");
say show(split /x??/, "ab");
say show(split /(?:)/, "ab");
