# Types in a signature, a default, and returns (D365).
use v5.42;
sub add(Int $aa, Int $bb = 10) returns Int {
    return $aa + $bb;
}
sub half(Num $x) returns Num {
    return $x / 2;
}
sub greet(Str $who, Str $how //= "Hello") returns Str {
    return "$how, $who";
}
sub first(Maybe[Str] $s, Any $else) returns Any {
    return $s // $else;
}
sub nothing() returns Maybe[Int] {
    return undef;
}
say add(1, 2);
say add(5);
say half(5);
say half(4);
say greet("you");
say greet("you", undef);
say greet(3, "Hi");
say first(undef, 9);
say first("s", 9);
say defined(nothing()) ? "defined" : "undef";
my @r = add(2, 2);
say scalar(@r), " @r";
