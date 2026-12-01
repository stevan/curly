use v5.42;
use experimental 'class';
class Bag :repr(HASH) {
    my method norm ($k) { lc $k }
    method put ($k, $v) { $self->{$self->&norm($k)} = $v; return $self }
    method get ($k) { $self->{$self->&norm($k)} }
    method dump () { join ",", map { "$_=$self->{$_}" } sort keys %$self }
    method each_pair ($f) { $f->($_, $self->{$_}) for sort keys %$self; return }
}
my $b1 = Bag->new(A => 1);
$b1->put(B => 2)->put(c => 3);
say $b1->dump;
say $b1->get("B") // "undef";
my @seen;
$b1->each_pair(sub ($k, $v) { push @seen, "$k$v" });
say "@seen";
say exists $b1->{A} ? "A" : "noA";
delete $b1->{A};
say $b1->dump;
my %copy = %$b1;
$copy{z} = 1;
say $b1->dump;
say scalar(keys %$b1);
say "done";
