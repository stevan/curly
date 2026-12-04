# stdin: a\nb\n
# The same written with defined, and the queue's loop, defined of an assignment (D393, D396).
use v5.42;
my Int @q = (3, 0, 5);
my Int $sum = 0;
while (defined(my Maybe[Int] $x = shift @q)) {
    my Int $n = $x;
    $sum += $n;
}
say $sum;
my Str $all = "";
while (defined(my Str $line = <STDIN>)) {
    chomp($line);
    $all .= "[$line]";
}
say $all;
