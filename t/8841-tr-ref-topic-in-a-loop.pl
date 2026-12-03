# kind: refused
# perl changes the array's element (T906).
use v5.42;
my @a = ("ab");
for (@a) {
    tr/a/b/;
}
