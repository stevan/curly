# kind: same
# .= in a loop, and what an append in place must leave alone (D324,
# T785): a hundred thousand appends, which under the test knobs (a
# collection at every allocation, the dead kept, a cap of 256 MB) ran out
# of memory when every .= copied; an older value appended to again, read
# as a number, appended to itself, kept with nothing else holding its
# buffer, as a hash key, past ASCII, in an element, and from a number and
# from undef.
use v5.42;
use utf8;
use open ':std', ':encoding(UTF-8)';
my $s = ""; $s .= "x$_," for 1 .. 100_000; say length $s;
my $p = "a" x 70; $p .= "b"; my $q = $p; $p .= "c"; $q .= "d"; $p .= "e";
say substr($p, -4), " ", substr($q, -4), " ", length($p), " ", length($q);
my $num = "0" x 70; $num .= "1.5"; my $keep = $num; $num .= "7";
say $keep + 1, " ", $num + 1;
my $e = "0" x 70; $e .= "2e3"; my $ke = $e; $e .= "5"; say $ke + 0, " ", length($e);
my $self = "s" x 64; $self .= "!"; $self .= $self; say length($self), " ", substr($self, 63, 4);
my @keep; my $g = "z" x 64;
for my $i (1 .. 100) { $g .= chr(65 + $i % 26); push @keep, $g; }
$g = "";
say length($keep[50]), " ", substr($keep[99], -3), " ", substr($keep[0], -2);
my %h; my $k = "k" x 64; $k .= "1"; my $k1 = $k; $k .= "2"; $h{$k1} = "one"; $h{$k} = "two";
say $h{"k" x 64 . "1"}, " ", $h{"k" x 64 . "12"}, " ", scalar(keys %h);
my $u = "é" x 40; $u .= "☺"; my $u1 = $u; $u .= "😀"; say length($u1), " ", length($u), " ", index($u, "😀"), " ", ord(substr($u1, -1));
my @arr = ("q" x 70); $arr[0] .= "1"; $arr[0] .= "2"; my %hh = (x => "w" x 70); $hh{x} .= "3"; say substr($arr[0], -2), substr($hh{x}, -1);
my $n = 5; $n .= "0" x 70; say length $n;
my $und; $und .= "y" x 70; say length $und;
