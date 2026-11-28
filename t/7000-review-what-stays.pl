# What the review of step 17a left in: a my method called from one below it, from an ADJUST and from a closure; an empty method called for nothing, for one value, and with a signature for a list; [ ] and { } whose later items change nothing an earlier one names; substr among arguments beside what does not change its string; a brace first in a key or in the brackets of sort and say where the guess of perl makes it a hash.
use v5.42;
use experimental 'class';
class A {
    field $x :param :reader = 'x';
    field $log = '';
    my method tag($n) { return "<$n>" }
    my method twice($n) { return $self->&tag($n) . $self->&tag($n) }
    ADJUST { $log = $self->&twice('a') }
    method log { $log }
    method hook { }
    method hook0() { }
    method hook1 { return }
    method later { my $f = sub ($n) { $self->&twice($n) }; return $f->('c') }
    method bump { $x .= '!'; return 'b' }
    method pair { my $r = [$self->bump, $x]; return "$r->@*" }
    method hash { my $h = { a => $self->bump, b => $x }; return "$h->{a}$h->{b}" }
}
my $o = A->new;
say $o->log, $o->later;
$o->hook;
$o->hook(1, 2);
my $s = $o->hook;
say defined($s) ? 'defined' : 'undef';
my @l = $o->hook0;
say scalar(@l);
@l = $o->hook1;
say scalar(@l);
say 'true' if $o->hook;
say $o->pair;
say $o->hash;
my $v = 'old';
sub ch() {
    $v = 'new';
    return 1;
}
sub two($p, $q) {
    return "$p$q";
}
say two(ch(), substr($v, 0, 2));
$v = 'old';
say two(substr($v . '', 0, 2), ch());
$v = 'old';
say two(substr($v, 0, 2), 1);
my $w = 'www';
say two(substr($w, 0, 2), ch());
say sprintf('%s%s', substr($w, 1), ch());
my @m = map { $_ . 'm' } substr($w, 0, 1), ch();
say "@m";
my %k = (1 => 'one', 2 => 'two');
say $k{{ k => 1 }->{k}}, $k{{ 'k', 2 }->{k}}, $k{{}->{k} // 1}, $k{+{ $w => 2 }->{www}};
my @s = sort(({ k => 'z' }->{k}), 'b');
say "@s";
say(({ K => 7 })->{K});
