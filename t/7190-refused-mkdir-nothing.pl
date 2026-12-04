# kind: refused
# perl makes the directory $_ names.
use v5.42;
for ("a") {
    mkdir();
}
