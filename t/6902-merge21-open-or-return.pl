# By hand, with perl's answers (the merge of step 21 into main, D290): after open(...) as a statement,
# what may follow is D260's, `or return`, `or next`, `or last` as well as `or die`, in a sub and in a method.
# file: in.txt=a\nb\n0
use v5.42;
use experimental 'class';
sub lines($name) { open(my $fh, '<', $name) or return -1; my @l = <$fh>; return scalar(@l); }
class Reader { method first($name) { open(my $fh, '<', $name) or return 'none'; my $l = <$fh>; chomp($l); return $l; } }
say lines('in.txt'), ' ', lines('missing.txt');
say Reader->new->first('in.txt'), ' ', Reader->new->first('missing.txt');
for my $n ('missing.txt', 'in.txt', 'other.txt') { open(my $fh, '<', $n) or next; say "opened $n"; }
for my $n ('in.txt', 'missing.txt', 'other.txt') { open(my $fh, '<', $n) or last; say "read $n"; }
open(my $fh, '<', 'in.txt') or die "no\n"; my $n = 0; my $l; do { $n++ } while ($l = <$fh>); say $n;
