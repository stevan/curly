# returns after a name with no signature, on a sub with no name, and a last expression for the return (D365, T951).
use v5.42;
sub seven returns Int {
    return 7;
}
sub last_expression(Int $n) returns Int {
    $n * 2;
}
my $f = sub (Int $n) returns Str {
    return "n=$n";
};
my $g = sub returns Int {
    return 3;
};
sub
    over_lines(Int $n)
    returns
    Int
{
    return $n + 1;
}
say seven();
say seven(1, 2);
say last_expression(4);
say $f->(2);
say $g->();
say over_lines(1);
