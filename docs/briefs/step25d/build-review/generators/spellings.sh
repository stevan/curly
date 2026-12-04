#!/bin/bash
# spellings.sh: every way found to spell a write of a scalar (and a few that
# are none: s///r, tr///r, a copy's s///), each put between `if (defined $m)
# {` and `my Str $n = $m;`. One line each: the spelling, perl's output on the
# erasure, the build's. A write is to be refused there, or by the parser.
here=$(cd "$(dirname "$0")/.." && pwd); tmp=$(mktemp -d)
while IFS= read -r W; do cat > $tmp/w.pl <<EOF
use v5.42;
sub und() { return undef; }
sub f(Maybe[Str] \$m, Maybe[Str] \$k, \$c) {
    my @arr = (1);
    if (defined \$m) {
        $W
        my Str \$n = \$m;
        say defined \$n ? "def" : "undef";
    }
    return 1;
}
f("abc", undef, 1);
EOF
echo "$W => $("$here/run.sh" $tmp/w.pl 2>&1 | grep -v '^---\|^===' | tr '\n' '|')"; done <<'EOF'
(($m), $k) = (undef, "x");
($k, ($m)) = ("x", undef);
my ($x, ($y, $m)) = (1, 2, undef);
($c ? $m : $k) = undef;
($k, $m)[1] = undef;
+$m = undef;
++(+$m);
chomp($k, $m);
chop($k, $m);
chomp(my $x = "a", $m);
($k, @arr[0, 1], $m) = (1, 2, 3);
(@arr, $m) = (1);
($m, my $x) = (undef, 1);
(my $x, $m) = (1);
($k, $m) = ($k, $m) = (1);
(undef, $m) = (1);
substr($m, 0, 1) = "x"; $m = substr($m, 5, 1);
substr($m, 0, 1, "x");
chop $m;
chomp $m;
undef $m;
undef($m);
$m =~ s/a/b/;
$m =~ tr/a-c/A-C/;
(+$m) =~ s/a/b/;
($m) =~ s/a/b/;
($m = $k // "q") =~ s/a/b/;
my $x = $m =~ s/a/b/r;
my $x = $m =~ tr/a/b/r;
($k = $m) =~ s/a/b/;
lc($m) =~ /a/ and ($m, $k) = ($k, $m);
$m = <STDIN>;
chomp($m = <STDIN>);
($m) = <STDIN>;
read(STDIN, $m, 3);
($m .= "x") x= 2;
$m x= 2;
$m .= $k // "z";
$m = $m . "x" unless $c;
push @arr, $m = undef;
@arr = ($m = undef);
$arr[$m = undef] = 1;
my %h = (a => 1); delete $h{$m = undef};
say "x" x (($m = und()) // 1);
my $r = [map { $m = undef } 1];
my $s = join ",", map { $_ } (1, $m = undef);
my $s = sprintf("%s", $m = undef);
return $m = undef if !$c;
my $s = sub { return 1; }->($m = undef);
print "", ($m = und()) // "";
my @l = (1) x ($m = und() // 1);
my ($x, $y) = @{[ $m = undef, 1 ]};
for $m (undef, "b") { say "x"; }
for my $x ($m) { $x = undef; }
for ($m) { $_ = undef; }
undef $_ for $m;
my @r = map { $_ = undef; 1 } $m;
my $r = \$m; $$r = undef;
my $s = "a @{[ $m = undef ]} b";
my $s = "a${\ ($m = undef)}b";
local $m = undef;
EOF
rm -rf $tmp
