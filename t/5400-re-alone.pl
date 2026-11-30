# perl: '1', a pattern alone matching $_ (D330).
use v5.42;
for ("a") {
    say /a/ ? 1 : 0;
}
