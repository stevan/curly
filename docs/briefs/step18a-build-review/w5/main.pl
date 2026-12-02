use v5.42;
use experimental 'class';
package Mm;
class Kk { method hi() { return "hi from Kk"; } }
class Other :isa(Kk) { method hi() { return "hi from Other"; } }
class Third { }
sub Third() { return "Kk"; }
my $o = Kk->new;
say $o isa Third ? "isa Third" : "not Third";
my %h = (Third => 1);
say join ",", keys %h;
say $h{Third};
print STDERR "to stderr\n";
print STDOUT "to stdout\n";
printf STDERR "%s\n", "pf";
my $l = <STDIN>;
say defined $l ? "line" : "eof";
say ref($o) eq "Kk" ? 1 : 0;
