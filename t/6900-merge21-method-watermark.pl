# By hand, with perl's answers (the merge of step 21 into main, T700 with 17a): a method call is a call
# for the watermark too, so a handle left in a slot of a block that has ended is closed before the method
# opens its file again.
use v5.42;
use experimental 'class';
class Journal {
    field $name :param;
    field $n = 0;
    method add($line) { open(my $fh, '>>', $name) or die "no $name\n"; print $fh "$line\n"; $n++; return $n; }
}
sub show($name) { open(my $r, q{<}, $name) or die "no $name\n"; my @l = <$r>; close($r) or die "no\n"; print "$name: ", @l; }
my $log = Journal->new(name => 'log.txt');
for my $i (1 .. 3) {
    { open(my $fh, '>>', 'log.txt') or die "no\n"; print $fh "loop $i\n"; }
    $log->add("method $i");
}
show('log.txt');
