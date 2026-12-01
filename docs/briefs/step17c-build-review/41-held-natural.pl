use v5.42;
use experimental 'class';
class Table :repr(HASH) {
    method add ($name, $score) { push @{ $self->{rows} }, { name => $name, score => $score }; return $self }
    method ranked () {
        my @r = sort { $b->{score} <=> $a->{score} || $a->{name} cmp $b->{name} } @{ $self->{rows} // [] };
        return map { sprintf("%-5s %3d", $_->{name}, $_->{score}) } @r;
    }
    method total () { my $t = 0; $t += $_->{score} for @{ $self->{rows} }; return $t }
    method mean () { return $self->total / scalar(@{ $self->{rows} }) }
}
class Matrix :repr(ARRAY) {
    method at ($i, $j) { return $self->[$i][$j] }
    method row ($i) { return @{ $self->[$i] } }
    method transpose () {
        my @t;
        for my $i (0 .. $#{ $self->[0] }) {
            for my $j (0 .. $#$self) { $t[$i][$j] = $self->[$j][$i] }
        }
        return __CLASS__->new(@t);
    }
    method show () { return join "\n", map { join " ", @$_ } @$self }
}
my $t = Table->new(rows => []);
$t->add(ann => 90)->add(bob => 72)->add(cy => 90);
say for $t->ranked;
say $t->total, " ", $t->mean;
my $m = Matrix->new([1, 2, 3], [4, 5, 6]);
say $m->transpose->show;
say $m->at(1, 2), " ", join("-", $m->row(0));
say ref $m->transpose, " ", ref $m->transpose->[0];
