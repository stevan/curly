use v5.42;
# The place's index is worked out once, before the match, and the store
# goes to that element: perl fetches $a[$i] first. The replacement changes
# $i, which is neither the place nor what it names (D76 names @a), so the
# rules accept it. A build that works the place out again at the store
# writes $a[1].
my @a = ("x", "x");
my $i = 0;
$a[$i] =~ s/x/$i++/e;
say "@a $i";                         # 0 x 1
my %h = (a => "x", b => "x");
my $k = "a";
$h{$k} =~ s/x/($k = "b")/e;
say "$h{a} $h{b} $k";                # b x b
