# make test     the unit tests, the golden tests (t/run.sh), and the
#               mechanical checks (t/checks.py: perl 5.42 gives every
#               test's expected output that perl can give; every model's
#               files are what it writes now; every test has its .expected)
# make unit     the unit tests alone (node:test): the compiler's passes,
#               and the runtime's, which are C programs
# make golden   the golden tests alone; JOBS=n runs n at once
# make checks   the mechanical checks alone
# make oracle   write every same and dies test's .expected from perl
# make census   run every probe of t/census/run/ and write t/census/census.json
#               (never by hand, and never from the compiler)
# make models   rerun every model and write its files (never patch them)
# make doctor   each tool's version; fails on a perl that isn't 5.42 with
#               64-bit integers and doubles
# make commits  every commit since origin/main that touches the
#               implementation names a decision or a plan step
# make hooks    install the commit-msg hook that checks that as you commit
# make sanitize the golden tests built with clang's UBSan and ASan, every
#               finding fatal; not part of make test, since it needs
#               clang's sanitizer runtime (Xcode has it; on Ubuntu,
#               apt-get install libclang-rt-18-dev). Run it after any
#               change to the runtime. It runs them twice: with the
#               collector's poison knob on, and off
# make check    type-check the compiler (needs `npm install` first)
# make decisions  the decision-log browser (tools/decisions/) for this
#               log and a64-slight's (A64=path, ../a64-slight by default),
#               with every document in docs/ beside it, as
#               build/decisions-*.html
# make guts     build/guts.html, the runtime's memory and execution drawn
#               (docs/guts/page.html): every size and offset read from the
#               runtime as compiled, every program shown run and held to perl,
#               every line of C quoted found in the C (tools/guts/build.py)
# make bench    every program of bench/ run under perl and compiled, each run
#               held to perl's output, and timed (D325); not part of make
#               test. BENCH="calls hash" runs some; BENCH_ARGS="--quick"
#               runs each once at its smallest size
# make grey-bench  write bench/grey-*.pl, grey-static's ports as
#               benchmarks, from bench/grey/ and the examples' classes
#               (tools/grey-bench.py); make test checks they are current
# make clean    remove build/
#
# The compiler emits C and the driver links it with cc (D3), so a binary
# runs on the machine that built it and nothing is cross-compiled.
# CURLY_PERL is the perl the checks ask (default: perl); CURLY_CC is the C
# compiler the driver and the runtime's tests call (default: cc).

test: unit golden checks

# The golden tests under another C compiler, since the cloud machine's cc
# is gcc and a Mac's is clang: CURLY_CC=clang make golden, or this.
golden-clang:
	@CURLY_CC=clang ./t/run.sh

# Twice: as the tests are always run, with a collected string's memory
# kept and marked dead, which the runtime itself checks; and with the
# poison knob off, so that the memory is really freed and it is the
# sanitizer that sees a use of it (step 7).
sanitize:
	@CURLY_CC="clang -fsanitize=undefined,address -fno-sanitize-recover=all" ./t/run.sh
	@CURLY_GC_POISON=0 CURLY_CC="clang -fsanitize=undefined,address -fno-sanitize-recover=all" ./t/run.sh

unit:
	node --test "compiler/tests/**/*.test.ts" "runtime/tests/**/*.test.ts" "t/harness/*.test.ts"

golden:
	@./t/run.sh

checks:
	@python3 t/checks.py

oracle:
	@python3 t/checks.py oracle --write

# Every probe of t/census/run/, compiled, run and held to perl; writes
# t/census/census.json, which make test checks and does not rewrite.
census:
	@python3 t/census.py

# Real time, so never part of make test (D325): build/bench/results.json.
bench:
	@python3 tools/bench.py $(BENCH_ARGS) $(BENCH)

grey-bench:
	@python3 tools/grey-bench.py

models:
	@python3 t/checks.py models --write

doctor:
	@python3 t/checks.py doctor

commits:
	@python3 t/checks.py commits

# The hooks directory asked of git, since in a worktree .git is a file
# and the hooks are the main checkout's.
hooks:
	@dir=$$(git rev-parse --git-path hooks) && mkdir -p "$$dir" && \
	printf '#!/bin/sh\nexec python3 t/checks.py commit-msg "$$1" --staged\n' > "$$dir/commit-msg" && \
	chmod +x "$$dir/commit-msg" && echo "installed $$dir/commit-msg"

check:
	npx tsc --noEmit

A64 ?= ../a64-slight
DEC = tools/decisions
# The project's other documents: every .md beside the log, these first
# and in this order, then the rest by name.
FIRST = LANGUAGE DESIGN SURFACE DIFFERENCES PLAN TRAPS BACKGROUND
# The workbench's own, copied into a project: a D12 in one is not this log's.
OTHER = PROCESS MODELS REPORT
DOCS = $(foreach f,$(FIRST),$(if $(wildcard $(1)/$(f).md),--doc $(1)/$(f).md)) \
	$(foreach p,$(sort $(filter-out $(1)/DECISIONS.md $(foreach f,$(FIRST) $(OTHER),$(1)/$(f).md),$(wildcard $(1)/*.md))),--doc $(p)) \
	$(foreach f,$(OTHER),$(if $(wildcard $(1)/$(f).md),--other $(1)/$(f).md))

decisions:
	@mkdir -p build
	@python3 $(DEC)/extract.py docs/DECISIONS.md -o build/decisions-curly.json $(call DOCS,docs) \
		$(if $(wildcard t/census/census.json),--census t/census/census.json)
	@python3 $(DEC)/page.py build/decisions-curly.json -o build/decisions-curly.html --name curly \
		--base https://github.com/pmmc-labs/esoteric-language-workbench/blob/main/docs/
	@if [ -f $(A64)/docs/DECISIONS.md ]; then \
		python3 $(DEC)/extract.py $(A64)/docs/DECISIONS.md -o build/decisions-a64-slight.json $(call DOCS,$(A64)/docs) && \
		python3 $(DEC)/page.py build/decisions-a64-slight.json -o build/decisions-a64-slight.html --name a64-slight \
			--base https://github.com/pmmc-labs/a64-slight/blob/main/docs/ \
			$(if $(wildcard $(A64)/editors/sublime/Slight/Slight.sublime-syntax),--syntax $(A64)/editors/sublime/Slight/Slight.sublime-syntax); \
	else echo "no $(A64)/docs/DECISIONS.md: set A64 to a64-slight's checkout"; fi

clean:
	rm -rf build

guts:
	@mkdir -p build
	@python3 tools/guts/build.py -o build/guts.html

# make index: docs/INDEX.md, one line per decision, plan step and trap
index:
	@python3 tools/index.py

.PHONY: test unit golden golden-clang sanitize checks oracle census bench grey-bench models doctor commits hooks check decisions guts index clean

# make exe SRC=examples/a.pl [NAME=n]: build each program of SRC (blank
# separated, no blanks inside a path) to build/exe/NAME, NAME being the
# file's name without .pl, and link it into the working directory as
# ./NAME. make exe-clean removes build/exe and the links it made.
# (Variables, not `make exe NAME file`: make would take the words for targets.)
exe:
	@sh tools/exe.sh "$(SRC)" "$(NAME)"

exe-clean:
	@sh tools/exe.sh -clean

.PHONY: exe exe-clean
