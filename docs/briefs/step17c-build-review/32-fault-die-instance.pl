use v5.42;
use experimental 'class';
class Err :repr(SCALAR) { method msg () { $$self } }
class NotFound :isa(Err) { }
class Bag :repr(HASH) { }
sub risky ($n) {
    die NotFound->new("missing $n") if $n == 1;
    die Bag->new(code => 7) if $n == 2;
    die "plain\n" if $n == 3;
    return "ok";
}
for my $n (0 .. 3) {
    try {
        say risky($n);
    } catch ($e) {
        if ($e isa Err) { say ref($e), ": ", $e->msg }
        elsif (ref $e eq 'Bag') { say "bag ", $e->{code} }
        else { print "string: $e" }
    }
}
my $x = Err->new("boom");
die $x;
