PYTHON ?= python3

.PHONY: test fields
test:
	$(PYTHON) -m unittest discover -s tests -v

fields:
	$(PYTHON) -m src.assembler examples/spec.yaml build/spec.bin --fields --test

.PHONY: demo copy shift vector1 vector2 vector3
demo: fields copy shift vector1 vector2 vector3

copy: RANGE = 100 105
shift: RANGE = 782 783
vector1 vector2 vector3: RANGE = 200 209

copy shift vector1 vector2 vector3:
	$(PYTHON) -m src.assembler examples/$@.yaml build/$@.bin
	$(PYTHON) -m src.interpreter build/$@.bin build/$@.json $(RANGE)
	cat build/$@.json
