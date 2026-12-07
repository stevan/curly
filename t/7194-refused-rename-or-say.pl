# kind: refused
# perl renames, and says so when it cannot.
use v5.42;
rename("a", "b") or say "no";
