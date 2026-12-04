# stdin: x\ny\n0
# while (my T $v = <H>) is the loop it reads as: the variable is a T in the body, and the store that ends it is not tested (D396).
use v5.42;
my Int $count = 0;
my Str @seen;
while (my Str $line = <STDIN>) {
    chomp($line);
    my Str $kept = $line;
    push @seen, $kept;
    $count++;
}
say "$count: @seen";
