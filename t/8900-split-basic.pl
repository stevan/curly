# D356: fields by a pattern; trailing empty fields go, -1 keeps them; a leading one stays; // between characters; a separator of some length first.
use v5.42;
sub show (@l) {
    return join("|", map { defined($_) ? "[$_]" : "u" } @l);
}
say show(split /,/, "a,b,,c,,");
say show(split /,/, "a,b,,c,,", -1);
say show(split /,/, ",a");
say show(split //, "abc");
say show(split //, "abc", 2);
say show(split //, "abc", -1);
say show(split /\s*/, " a b");
say show(split /\b/, "a b");
say show(split /,/, "");
say show(split /,/, "", -1);
say show(split(/;/, "x;y"));
