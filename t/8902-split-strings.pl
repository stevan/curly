# D356: a string none of whose characters a pattern reads is the pattern of them; the empty string is //.
use v5.42;
sub show (@l) {
    return join("|", map { defined($_) ? "[$_]" : "u" } @l);
}
say show(split ",", "a,b");
say show(split "::", "A::B::C");
say show(split "\t", "a\tb");
say show(split "#", "a#b");
say show(split "}", "a}b");
say show(split "-", "a-b-");
say show(split "ab", "xaby");
say show(split "  ", "a  b c");
say show(split "", "abc");
