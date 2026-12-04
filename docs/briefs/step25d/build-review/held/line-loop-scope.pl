use v5.42;
my @f;
my $i = 0;
while (my Str $l = <STDIN>) {
    last if $i++ > 5;
}
say $i;
my Maybe[Str] $l = "outer";
while (my Str $l = <STDIN>) { say "never"; }
say $l // "undef";
