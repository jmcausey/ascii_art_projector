.PHONY: install install-dev test lint fetch project clean

install:
	python -m pip install .

install-dev:
	python -m pip install -e '.[dev]'

test:
	python -m pytest

lint:
	python -m compileall -q ascii_art_projector tests

fetch:
	ascii-art-projector

project:
	bash scripts/project.sh

clean:
	rm -f RANDOM
	rm -rf .pytest_cache build dist *.egg-info
