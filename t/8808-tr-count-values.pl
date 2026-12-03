# T904, D354: a count reads any value, a constant, an expression, a number, $_.
use v5.42;
say "abcabc" =~ tr/a//;
say "abc" . "aaa" =~ tr/a//;
say 112131 =~ tr/1//;
say 3.25 =~ tr/0-9//;
my @w = grep { $_ =~ tr/a// } ("ab", "cd", "aa");
say "@w";
for ("x,y,z") {
    say tr/,//;
}
my $empty = "";
say $empty =~ tr/a//;
say "abc" =~ tr///;
