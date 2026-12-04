use v5.42;
my @aoa = ([1, 2], [3]); my %hoa; push @{ $hoa{k} }, 2; say ref($aoa[0]), " ", ref($hoa{k}), " ", scalar(@{ $hoa{k} });
