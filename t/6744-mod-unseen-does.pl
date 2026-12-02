# kind: refused
# inc: t/6744-mod-unseen-does.lib
# the roles perl takes it.
use v5.42;
use experimental 'class';
use A;
class Kid :does(Rr) { }
