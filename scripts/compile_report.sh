#!/usr/bin/env bash
# Compile report/main.tex locally into build/report/ (git-ignored), so report/ keeps only main.tex,
# references.bib and figures/. On Overleaf none of this is needed: set main.tex as the main file.
# Run from blind-spots/:   bash scripts/compile_report.sh
set -uo pipefail
OUT=../build/report
mkdir -p build/report
cd report
pdflatex --enable-installer -interaction=nonstopmode -output-directory=$OUT main.tex > $OUT/pass1.txt 2>&1
(cd $OUT && BIBINPUTS="../../report;" bibtex main > bibtex.txt 2>&1)
pdflatex -interaction=nonstopmode -output-directory=$OUT main.tex > $OUT/pass2.txt 2>&1
pdflatex -interaction=nonstopmode -output-directory=$OUT main.tex > $OUT/pass3.txt 2>&1
grep -o "Output written on .*" $OUT/pass3.txt || echo "no PDF written; see build/report/main.log"
