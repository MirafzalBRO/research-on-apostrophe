# Reproduce the reanalysis, figures, tables and the paper (CPU only). See README.md.
PY ?= python

.PHONY: all inputs reanalysis original paper verify test clean-results

all: reanalysis paper verify

inputs:
	$(PY) analysis/fetch_inputs.py

# pre-registered analysis, unchanged (writes to a temporary file; compare with summary.json)
original:
	cd experiments/belebele && $(PY) analyze_belebele.py --data ../../data/belebele/uzn_Latn.jsonl \
	  --runs outputs/run_d034ebb --out /tmp/summary_check.json && \
	  $(PY) -c "import json;a=json.load(open('/tmp/summary_check.json'));b=json.load(open('outputs/run_d034ebb/summary.json'));print('identical to summary.json:',a==b);exit(a!=b)"

reanalysis:
	cd analysis && $(PY) tokenization_audit.py && $(PY) annotation_audit.py && $(PY) reanalyze.py \
	  && $(PY) figures.py && $(PY) tables.py

paper:
	$(PY) manuscript/build.py

verify:
	cd analysis && $(PY) verify_manuscript.py

test:
	cd experiments/pilot && $(PY) -m pytest -q tests
	cd experiments/belebele && $(PY) -m pytest -q tests
	$(PY) -m pytest -q analysis/tests
