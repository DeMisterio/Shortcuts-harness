PYTHON ?= python3
export PYTHONPATH := src

.PHONY: build sign check originals inspect benchmark fixture package release
build:
	$(PYTHON) src/build.py
sign: check
	$(PYTHON) src/build.py main --sign
originals:
	@if [ -d original ] || [ -e NoteCode-v5.shortcut ] || [ -e NoteCode-v5-unsigned.shortcut ]; then \
		shasum -a 256 -c original/SHA256SUMS && \
		cmp NoteCode-v5.shortcut original/NoteCode-v5.shortcut && \
		cmp NoteCode-v5-unsigned.shortcut original/NoteCode-v5-unsigned.shortcut; \
	fi
check: originals
	$(PYTHON) -m unittest discover -s tests -v
inspect: build
	$(PYTHON) src/inspect_workflow.py
package: check
	$(PYTHON) src/release.py
release: sign
	$(PYTHON) src/release.py
benchmark:
	$(PYTHON) src/build.py neon --sign
	$(PYTHON) src/build.py neon-resume --sign
fixture:
	$(PYTHON) src/build.py fixture --sign
	$(PYTHON) src/build.py fixture-resume --sign
