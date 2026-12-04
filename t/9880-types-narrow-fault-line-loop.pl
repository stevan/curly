# kind: fault
# stdin: 4\n5\n
# The line is held to the type as the body is entered (D396).
use v5.42;
my Int $sum = 0;
say "before";
while (my Int $n = <STDIN>) {
    $sum += $n;
}
say $sum;
