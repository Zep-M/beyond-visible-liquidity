#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../paper"
pandoc manuscript.md --from markdown+tex_math_dollars --lua-filter=../scripts/paper_tables.lua --pdf-engine=xelatex -V mainfont='DejaVu Serif' -o beyond_visible_liquidity.pdf
