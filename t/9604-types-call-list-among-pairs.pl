# A list among the values of new moves every pair after it, and nothing after it is held (T968).
use v5.42;
use experimental "class";
class P {
    field $x :param; field $u :param = 0; field $w :param = 0; field $s :param = 0;
    field Int $n :param :reader = 7; field $y :param = 0;
}
sub g() { return ("u", "w") }
my $p = P->new(x => g(), n => "s", y => g());
say $p->n;
