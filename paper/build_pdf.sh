#!/usr/bin/env bash
# Build the QWSE paper PDFs (English and Italian) from paper/src/paper_en.md.
#   bash paper/build_pdf.sh
# Steps: regenerate the SVG figures from the measured data, convert them to PDF (vector) with rsvg-convert,
# then pandoc + tectonic (XeTeX) with Noto fonts. Output: paper/QWSE_paper_en.pdf.
set -euo pipefail
cd "$(dirname "$0")"
[ -f make_figures.py ] && python3 make_figures.py > /dev/null || true
mkdir -p build/figs
for f in figures/*.svg; do
  rsvg-convert -f pdf -o "build/figs/$(basename "${f%.svg}").pdf" "$f" 2>/dev/null
done
for lang in en; do
  pandoc "src/paper_$lang.md" -o "QWSE_paper_$lang.pdf" --pdf-engine=tectonic \
    --resource-path=.:build --toc --toc-depth=2 --number-sections \
    -V documentclass=article -V papersize=a4 -V fontsize=10pt -V geometry:margin=2.1cm \
    -V mainfont="Noto Serif" -V sansfont="Noto Sans" -V monofont="Noto Sans Mono" \
    -V colorlinks=true -V linkcolor=blue -V urlcolor=blue -V toccolor=black \
    -H src/preamble.tex 2> "build/pandoc_$lang.log" || { tail -20 "build/pandoc_$lang.log"; exit 1; }
  echo "QWSE_paper_$lang.pdf $(stat -c %s "QWSE_paper_$lang.pdf") bytes"
done
