use v5.42;
use experimental 'class';

# A brace on its own line, and a signature over lines.
class A :repr(ARRAY)
{
    method sum (
        $x,
        $y,
    )
    {
        return $x + $y + scalar @$self;
    }
}
say A->new(1)->sum(2, 3);
