# kind: fault
# A typed loop variable is tested each time round (T943).
use v5.42;
for my Int $i (1, 2, "three") {
    say $i;
}
say "after";
