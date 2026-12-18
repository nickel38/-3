PYTHON ?= python3

.PHONY: test fields
test:
	$(PYTHON) -m unittest discover -s tests -v

fields:
	$(PYTHON) -m src.assembler examples/spec.yaml build/spec.bin --fields
