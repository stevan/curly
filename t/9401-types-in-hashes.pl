# A typed hash: its values are of the type, its keys strings (D374).
use v5.42;
my Int %count;
$count{$_}++ for qw(a b a c a);
$count{d} = 4;
$count{d} += 1;
say join ",", map { "$_=$count{$_}" } sort keys %count;
my Str %name = (1 => "one", 2 => "two");
$name{3} = 3;
say join ",", map { "$_=$name{$_}" } sort keys %name;
my Int $gone = delete($count{d}) // 0;
say $gone, " ", exists $count{d} ? "there" : "gone";
my Int %copy = (z => 26);
%copy = ();
say scalar(%copy), " ", scalar(%count);
my Num %price = (apple => 1.5, pear => 2);
my Num $total = 0;
for my Num $p (sort { $a <=> $b } values %price) {
    $total += $p;
}
say $total;
