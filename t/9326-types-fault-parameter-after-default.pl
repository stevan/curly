# kind: fault
# A parameter after one whose default ran: the fault still names the call's line.
use v5.42;
sub two(Str $s = "d", Int $n = 3.5) {
    return "$s $n";
}
say two("a", 1);
say two();
