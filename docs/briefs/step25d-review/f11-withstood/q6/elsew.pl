use v5.42;
my @subs; while (my Maybe[Str] $line = <STDIN>) { push @subs, sub { return defined($line) ? "[$line]" : "undef" }; last; } print $_->(), "\n" for @subs;
