use v5.42;
use experimental "class";
# One field of a role, refused at new's pair as "of C" and at its writer as "of R".
role R { field Int $n :param :reader :writer = 1; }
class C :does(R) { }
my C $c = C->new;
$c->set_n("s");
say C->new(n => "s")->n;
