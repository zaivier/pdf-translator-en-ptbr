VENV=.venv
PYTHON=$(VENV)/Scripts/python
PIP=$(VENV)/Scripts/pip

install:
	python -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

translate:
	$(PYTHON) -m src.app.main

clean:
	rm -rf $(VENV) output/*.md __pycache__ ./**/__pycache__
