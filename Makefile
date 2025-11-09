VENV = venv_mlshim
PYTHON = ${VENV}/bin/python
PIP = ${VENV}/bin/pip
RUFF = ${VENV}/bin/ruff
MYPY = ${VENV}/bin/mypy
PYTEST = ${VENV}/bin/pytest

${VENV}:
	python3 -m venv ${VENV}
	${PIP} install --upgrade pip setuptools wheel
	${PIP} install -e .

install: ${VENV}
	${PIP} install -e ".[dev]"

lint: ${VENV}
	${RUFF} check .

format: ${VENV}
	${RUFF} format .

typecheck: ${VENV}
	${MYPY} .

test: ${VENV}
	${PYTEST}

.PHONY: install lint format typecheck test
