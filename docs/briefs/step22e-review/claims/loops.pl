use v5.42;
my $i = 0;
while ($i < 3) { $i++ }
until ($i == 0) { $i-- }
my $t = 0;
for (my $j = 0; $j < 3; $j++) { $t += $j }
$t -= 1;
my $u = $t || 5;
print "$i $t $u\n" unless $i;
