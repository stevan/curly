# D240, T894: lazy quantifiers in split, where the next search goes again through places the last match went through.
use v5.42;
use utf8;
use open ":std", ":encoding(UTF-8)";
sub show (@l) {
    return join("|", map { defined($_) ? "[$_]" : "u" } @l);
}
say show(split /[^\x{e9}_]*?/, " a");
say show(split / {0,2}[^\wa-c_]??/, "\x{e9}\x{e9}Bcaba ,a-\n- ");
say show(split /[\s]*?/, "-b;a \x{663}bb_  a\x{e9};", -1);
say show(split /a{0,2}\s*?/, "\x{a0}a\x{a0}");
say show(split /x*?/, "axxb");
say show(split /(?:a|b)*?/, "abab", -1);
