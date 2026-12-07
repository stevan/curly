# kind: refused
# perl tests $_.
use v5.42;
for ("a") {
    say -e ? "y" : "n";
}
