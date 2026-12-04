# not run whole: each line is one program, "use v5.42; $_ = 'f';" before it, f a file of 5 bytes
say -s . "x";          # 5x      ($_, then the dot)
say -s .5;             # undef   (of the file ".5")
say -s >> 1;           # 2
say -s == 5;           # 1
say -s // 2;           # 5
say -s ? 1 : 2;        # 1
say -s =~ /5/;         # 1
say -s lt 1;           # ""      ($_, then lt)
say -s + 1;            # undef, and "Use of -s without parentheses is ambiguous" (of the file "1")
say -s - 1;            # the same (of "-1")
say -s * 2;            # undef, "-s on unopened filehandle 2"
say -s < 9;            # does not compile: Unterminated <> operator
say -s <=> 3;          # does not compile
say -s / 2;            # does not compile: a pattern
say -s x 2;            # does not compile
say -s ** 2;           # does not compile
say -s % 2;            # undef (of the hash %2)
say -s & 1;            # dies: Undefined subroutine &main::1
say -s [0];            # undef (of an array's address)
say -s !1;             # undef (of "")
say -s not 1;          # undef
say -s << 1;           # dies: bare << 
