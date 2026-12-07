import sys
n = int(sys.argv[1]); op = sys.argv[2] if len(sys.argv) > 2 else '+'
lines = ["use v5.42;", "no warnings 'recursion';", f"# {n} statements of arithmetic in a sub that recurses until the limit (D68).",
         "sub f($n) {", "    my $x = $n;"]
for i in range(n):
    lines.append(f"    $x = $x {op} {i % 7 + 1};")
lines += ["    return $x + f($n + 1);", "}", "say f(0);"]
print("\n".join(lines))
