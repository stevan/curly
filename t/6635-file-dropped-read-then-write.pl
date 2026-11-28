# By hand, with perl's answers (step 21b, T700): a handle that nothing the program can name holds is
# closed before an open of its file, though a slot of the frame that no statement will read again still had it.
use v5.42;
sub show($name) { open(my $r, q{<}, $name) or die "no $name\n"; my @l = <$r>; close($r) or die "no\n"; print "$name: ", @l; }
open(my $w0, '>', 'f.txt') or die "no\n"; print $w0 "0\n"; close($w0) or die "no\n";
for my $i (1 .. 3) {
    { open(my $r, '<', 'f.txt') or die "no\n"; my $l = <$r>; chomp $l; say "read $l"; say eof($r) ? "end" : "more"; }
    open(my $w, '>', 'f.txt') or die "no\n"; print $w "$i\n";
}
show('f.txt');
