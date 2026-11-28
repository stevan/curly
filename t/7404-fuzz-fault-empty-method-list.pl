# kind: fault
# An empty method with no signature is the object to perl where a list is
# wanted, and undef where one value is (D321, T781): perl prints `each
# A=OBJECT(0x...)`. A fault where a list is wanted; for nothing and for one
# value it is as perl has it.
use v5.42;
use experimental 'class';
class A {
    method add {
    }
}
my $o = A->new;
$o->add;
say defined($o->add) ? "defined" : "undef";
say("each ", $o->add);
say "not reached";
