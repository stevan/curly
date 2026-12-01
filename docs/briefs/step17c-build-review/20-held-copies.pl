use v5.42;
use experimental 'class';
class Stack :repr(ARRAY) {
    method items () { return @$self }
    method copy () { my @c = @$self; return \@c }
    method sorted () { my @s = sort { $a <=> $b } @$self; return \@s }
    method me () { return $self }
    method spl () { return [splice(@$self, 0, 1)] }
}
my $s = Stack->new(3, 1, 2);
say ref $s;
my @i = $s->items; say "@i";
say ref $s->copy;
say ref $s->sorted;
say ref $s->me;
say $s->me == $s ? "same" : "diff";
say ref $s->spl;
@$s = sort { $a <=> $b } @$s;
say ref $s, " @$s";
my @arr = (5,6);
my $t = Stack->new(@arr);
push @arr, 7;
say scalar(@$t);
my $u = Stack->new(@$t);
say ref $u, " ", $u == $t ? "same" : "diff";
my $w = Stack->new($t);
say ref $w->[0];
say "$$w[0][1]";
