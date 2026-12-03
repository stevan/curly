# kind: refused
# perl does not compile it: Can't modify constant item in transliteration (tr///) (T904).
use v5.42;
say "abc" =~ tr/a/b/;
