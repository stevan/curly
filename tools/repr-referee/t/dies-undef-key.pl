use v5.42;
use experimental "class";
# dies: An undef key for "R"
class R :repr(HASH) { }
my $k;
R->new($k, 1);
