# kind: refused
# perl changes the list's own element (D360).
use v5.42;
my @a = ("abc");
for (@a) {
    s/a/b/;
}
