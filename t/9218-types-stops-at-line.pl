# kind: dies
# A type over lines, and a comment after returns: erased, perl names the line the source has (T944).
use v5.42;
sub pick(Int $n)
    returns    # one of the two
    Str
{
    return $n ? "one" : "none";
}
my Maybe[Int] $m = 3;
say pick($m // 0);
die "stopped";
