use v5.42;
use experimental 'class';
class Stack :repr(ARRAY) {
    method me () { return \@$self }
}
my $s = Stack->new(1, 2);
my @refs = $s->me;
say scalar(@refs), " ", ref $refs[0], " ", ($refs[0] == $s ? "same" : "diff");
