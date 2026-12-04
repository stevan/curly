# A Maybe of a typed reference: undef, or a reference to a container of the stamp (D377, D366).
use v5.42;
sub total(ArrayRef[Int] $xs) returns Int {
    my Int $t = 0;
    $t += $_ for @$xs;
    return $t;
}
my Maybe[ArrayRef[Int]] $m;
say defined($m) ? "set" : "undef";
$m //= [1, 2];
say total($m // die "none");
$m //= [9];
say "@$m";
$m = undef;
$m ||= [3];
say "@$m";
sub find(Str $k) returns Maybe[HashRef[Int]] {
    my Int %h = (n => 1);
    return $k eq "n" ? \%h : undef;
}
my $got = find("n");
my Int $n = $got->{n};
say $n, " ", defined(find("zz")) ? "found" : "none";
sub first_of(Maybe[ArrayRef[Str]] $xs) returns Str {
    return defined($xs) ? ($xs->[0] // "empty") : "nothing";
}
my Str $none = first_of(undef);
my Str $empty = first_of([]);
say "$none $empty ", first_of(["a"]);
