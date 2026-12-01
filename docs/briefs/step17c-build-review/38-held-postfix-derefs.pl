use v5.42;
use experimental 'class';
class Row :repr(ARRAY) {
    method a () { return join ",", $self->@* }
    method c () { return $#$self . $#{$self} . $self->$#* }
    method d () { my @s = $self->@[0, 1]; return "@s" }
    method e () { return scalar($self->@*) }
    method f () { $self->[5] = 1; return scalar @$self }
    method g () { return defined $self->[4] ? "def" : "undef" }
    method h () { my @x = splice(@$self, 1, 2); return "@x|" . scalar(@$self) }
}
class Bag :repr(HASH) {
    method a () { return join ",", sort keys $self->%* }
    method c () { my @v = $self->@{qw(x y)}; return "@v" }
    method d () { delete $self->{x}; return exists $self->{x} ? "still" : "gone" }
}
class Box :repr(SCALAR) {
    method a () { return $self->$* }
    method b () { $self->$* .= "!"; return $$self }
}
my $r = Row->new(1, 2, 3);
say $r->a; say $r->c; say $r->d; say $r->e; say $r->f; say $r->g; say $r->h;
my $h = Bag->new(x => 1, y => 2);
say $h->a; say $h->c; say $h->d; say $h->a;
my $bx = Box->new("hi");
say $bx->a; say $bx->b;
