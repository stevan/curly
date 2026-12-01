# kind: fault
# The referee dies: a key given twice (D340). The message shows 200 bytes
# of the key at most, never half a character (step 17c's build review,
# finding 9): "a" and 99 of the 150 two-byte characters, where the 200th
# byte is half of the 100th.
use v5.42;
use utf8;
use open ':std', ':encoding(UTF-8)';
use experimental 'class';
class Record :repr(HASH) { }
my $k = "a" . ("é" x 150);
say "before";
Record->new($k => 1, $k => 2);
