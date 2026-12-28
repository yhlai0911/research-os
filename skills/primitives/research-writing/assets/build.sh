#!/bin/sh
set -eu
cd "$(dirname "$0")"
export TZ=UTC LC_ALL=C SOURCE_DATE_EPOCH=1704067200 FORCE_SOURCE_DATE=1
engine=xelatex
if grep -q '^\\documentclass.*{IEEEtran}' main.tex; then engine=pdflatex; fi
run_tex() {
    "$engine" -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex
}
run_tex
if [ -f main.bcf ]; then
    biber main
elif grep -q '^\\citation{' main.aux; then
    bibtex main
fi
run_tex
run_tex
run_tex
if grep -Ei 'undefined (citations?|references?)|undefined on input line|missing character:|multiply defined|rerun to get|overfull \\[hv]box' main.log; then
    exit 1
fi
