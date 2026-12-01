use v5.42;
use experimental 'class';
class Fn :repr(CODE) {
    method call (@a) { return $self->(@a) }
    method twice ($x) { return $self->($self->($x)) }
}
my $f = Fn->new(sub ($x) { $x * 2 });
say $f->(3);
say $f->call(6);
say $f->twice(7);
my $l = Fn->new(sub { return (1, 2, 3) });
my @all = $l->();
say scalar(@all);
my $fact;
$fact = Fn->new(sub ($k) { $k <= 1 ? 1 : $k * __SUB__->($k - 1) });
say $fact->(5);
my $g;
$g = sub ($k) { return ref(__SUB__) . ($k ? "" : "") };
my $gi = Fn->new($g);
say $gi->(1);
my $gii = Fn->new($gi);
say $gii->(1);
my @s = sort { $f->($a) <=> $f->($b) } (3, 1, 2);
say "@s";
my @m = map { $f->($_) } (1, 2);
say "@m";
my $c = 0; my $counter = Fn->new(sub { ++$c });
$counter->(); $counter->();
say $counter->();
say $f->call(9);
