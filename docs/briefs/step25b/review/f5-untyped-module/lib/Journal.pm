use v5.42;
package Journal;
# No annotation in this file.
my @entries;
sub entries { return \@entries }
sub note($what) { push @entries, $what; return scalar(@entries) }
1;
