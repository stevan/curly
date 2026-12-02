use v5.42;
use Menu;
say join "|", grep { !m{^/opt} } @INC;
