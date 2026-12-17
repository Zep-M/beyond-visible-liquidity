.PHONY: install test examples figures verify paper
install:
	python -m pip install -e '.[dev]'
test:
	python -m pytest -q
examples:
	python -m examples.research_demo
figures:
	python scripts/make_figures.py
verify:
	python scripts/verify_results.py

paper:
	bash scripts/build_paper.sh
