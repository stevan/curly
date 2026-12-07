# kind: refused
# perl removes the file $_ names.
use v5.42;
for ("a") {
    unlink();
}
