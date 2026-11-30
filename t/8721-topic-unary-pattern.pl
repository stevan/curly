# kind: refused
# perl warns: Use of "uc" without parentheses is ambiguous, then prints 1 (T798, D328).
use v5.42;
for ("ab") {
    say uc /a/;
}
