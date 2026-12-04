#!/bin/bash
# defaults.sh: D395. `$v //= E; my Int $n = $v;` for each E that might be
# thought an Int and is undef, a Num or an unsigned integer to perl. One line
# each: E, perl's output on the erasure, the build's. No line may end with
# the build printing what is no Int.
here=$(cd "$(dirname "$0")/.." && pwd); tmp=$(mktemp -d)
while IFS= read -r E; do cat > $tmp/x.pl <<EOF
use v5.42;
my \$any = \$ARGV[0] // 3;
my Maybe[Str] \$s;
my Int @a = (1, 2);
my Maybe[Int] \$v;
\$v //= $E;
my Int \$n = \$v;
say defined \$n ? \$n : "undef";
EOF
echo "$E => $("$here/run.sh" $tmp/x.pl 2>&1 | grep -v '^---\|^===' | tr '\n' '|')"; done <<'EOF'
int(1e30)
abs(-9223372036854775807 - 1)
-(-9223372036854775807 - 1)
9223372036854775807 + 1
10 ** 2
7 / 7
"3" + 4
~0
1 << 70
-1 >> 1
hex("ffffffffffffffff")
oct("0xffffffffffffffff")
9223372036854775807 * 1
int($any / 2)
length($any)
length($s)
$a[5]
pop @a
ord("")
index("abc", "z")
1 <=> 2
(9**9**9 - 9**9**9) <=> 1
"abc" cmp "abd"
scalar(@ARGV)
-7 % 3
int(-0.5)
0 + "12abc"
int("inf")
int("nan")
9223372036854775807 % -1
(-9223372036854775807 - 1) / -1
int((-9223372036854775807 - 1) / -1)
abs(int(-9.3e18))
int(9223372036854775807.0)
1 x 3
- "5"
+"5"
undef
$v
$any
EOF
rm -rf $tmp
