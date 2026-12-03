use v5.42;
# After ${1}, as after ${x}, everything is text; and after $1, '::' and
# '->' and a word are text too: perl reads no package variable there.
my $s = "ab"; $s =~ s/(a)/[${1}[0]]/; say $s;     # [a[0]]b
$s = "ab"; $s =~ s/(a)/[$1::x]/; say $s;          # [a::x]b
$s = "ab"; $s =~ s/(a)/[$1->x]/; say $s;          # [a->x]b
$s = "ab"; $s =~ s/(a)/[$&x]/; say $s;            # [ax]b
$s = "Foo::Bar"; $s =~ s/(\w+)::(\w+)/$2::$1/; say $s;   # Bar::Foo
