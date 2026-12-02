# kind: refused
# inc: t/6742-mod-unseen-new.lib
# perl makes one: B was loaded by A.
use v5.42;
use experimental 'class';
use A;
my $o = Base->new;
