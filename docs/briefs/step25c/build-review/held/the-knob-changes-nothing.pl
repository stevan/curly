use v5.42;
use experimental "class";
# A typed method that prints as it goes, called wherever a call can stand.
class Ctr { field Int $n = 0; method next() returns Int { $n = $n + 1; say "tick $n"; return $n } method me() returns Ctr { say "me"; return $self } method pair() returns Int { return $self->next + $self->me->next }
  method lst() returns ArrayRef[Int] { return [$self->next, $self->next] } }
my Ctr $c = Ctr->new;
my Int $x = $c->next; my Int $y = $c->me->me->next + $c->next * 2; say "$x $y";
say $c->pair; my @all = ($c->next, $c->me->next); say "@all";
my ArrayRef[Int] $l = $c->lst; say "@$l";
my Int @arr = ($c->next, $c->next); say "@arr"; say $c->next for 1..2;
my Int %h = (k => $c->next); say $h{k}; $c->next; $c->me;
if ($c->next > 3) { say "big" } while ($c->next < 20) { } say $c->next ? "t" : "f";
