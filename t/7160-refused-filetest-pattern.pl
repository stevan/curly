# kind: refused
# perl warns that it is ambiguous, and tests a file named for whether the pattern matched.
use v5.42;
for ("a") {
    say -e /a/;
}
