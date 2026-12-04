use v5.42;
my @subs; while (defined(my Maybe[Str] $line = <STDIN>)) { push @subs, sub { return defined($line) ? "[$line]" : "undef" }; } print $_->(), "\n" for @subs;
