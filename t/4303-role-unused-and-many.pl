# A role no class does is read where it stands and must compile there
# (D335, T815): it is no error, and nothing of it runs. A role whose
# sub-roles conflict over a method is no error until a class does it, as
# the roles perl propagates the conflict (the review's 03). And many
# objects of classes with roles, in data, through a collection: each
# object's role fields its own.
use v5.42;
use experimental 'class';
role Unused {
    field $u = 1;
    method used { $u + 1 }
    ADJUST { $u = 2 }
}
role First { method m { 1 } }
role Second { method m { 2 } }
role Conflicted :does(First, Second) { }
role Point {
    field $px :param = 0;
    field $py :param = 0;
    method px { $px }
    method py { $py }
    method moved($dx, $dy) { __CLASS__->new(px => $px + $dx, py => $py + $dy, name => $self->name) }
}
role Labelled {
    field %labels;
    method label($k, $v) { $labels{$k} = $v; return $self }
    method labels { join(",", map { "$_=$labels{$_}" } sort keys %labels) }
}
class Spot :does(Point, Labelled) {
    field $name :param :reader;
}
my @spots;
for my $i (1 .. 200) {
    my $s = Spot->new(px => $i, py => -$i, name => "s$i");
    $s = $s->moved(1, 1)->label(at => $i);
    push @spots, $s;
}
my $sum = 0;
$sum += $_->px + $_->py for @spots;
say scalar(@spots), " ", $sum, " ", $spots[9]->name, " ", $spots[9]->labels, " ", $spots[199]->px;
