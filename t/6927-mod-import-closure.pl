# inc: t/6927-mod-import-closure.lib
# D350: an export closes over its file's variables, and gives back a sub that does.
use v5.42;
use Counter qw(counter total);
my $c1 = counter(10);
my $c2 = counter(100);
say $c1->();
say $c1->();
say $c2->();
say total();
